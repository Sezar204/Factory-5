"""Import API routes (Import context).

Import behavior is preserved from the legacy implementation: files are
parsed, column mappings applied, and an ``ImportCompletedEvent`` is
published. Operational-model regeneration is triggered automatically by
the event handler chain (see core/event_handlers.py).
"""

import io
import json
from uuid import uuid4

import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse

from src.application.helpers import publish_event
from src.domain.models.events import ImportCompletedEvent

router = APIRouter(prefix="/api/v1/factories/{factory_id}/import", tags=["import"])


@router.get("/template")
async def download_template(factory_id: str, template_type: str = "products"):
    templates = {
        "products": {
            "Product Code": "", "Product Name": "", "Category": "",
            "Unit": "", "Weight": "", "Cost": "", "Price": "", "Status": "Active"
        },
        "customers": {
            "Customer Code": "", "Customer Name": "", "Email": "",
            "Phone": "", "Address": "", "City": "", "Country": ""
        },
        "suppliers": {
            "Supplier Code": "", "Supplier Name": "", "Email": "",
            "Phone": "", "Address": "", "Lead Time": "", "Payment Terms": ""
        },
        "inventory": {
            "Product Code": "", "Warehouse": "", "Quantity": "",
            "Unit": "", "Reorder Level": "", "Safety Stock": ""
        },
        "sales": {
            "Order Number": "", "Customer Code": "", "Product Code": "",
            "Quantity": "", "Unit Price": "", "Order Date": "", "Delivery Date": ""
        },
        "production": {
            "Order Number": "", "Product Code": "", "Quantity": "",
            "Line": "", "Start Date": "", "End Date": "", "Status": "Planned"
        }
    }

    template_data = templates.get(template_type, templates["products"])
    df = pd.DataFrame([template_data])

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Template')

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=template_{template_type}.xlsx"}
    )


@router.post("/preview")
async def preview_import(factory_id: str, file: UploadFile = File(...), template_type: str = "products"):
    content = await file.read()
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))

    preview_data = df.head(10).to_dict(orient='records')
    headers = df.columns.tolist()

    return {
        "headers": headers,
        "rows": preview_data,
        "total_rows": len(df),
        "valid_rows": len(df),
        "invalid_rows": 0
    }


@router.post("")
async def import_data(
    factory_id: str,
    file: UploadFile = File(...),
    mappings: str = Form(...),
    template_type: str = "products"
):
    content = await file.read()
    if file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
    else:
        df = pd.read_excel(io.BytesIO(content))

    try:
        mapping_list = json.loads(mappings)
        column_map = {}
        for m in mapping_list:
            if m['is_mapped'] and m['target_field']:
                column_map[m['source_column']] = m['target_field']

        df.rename(columns=column_map, inplace=True)
        required_fields = list(column_map.values())
        df = df[required_fields]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid column mapping: {str(e)}"
        )

    # 🔔 Publish ImportCompletedEvent — the Operational Model regeneration
    # is triggered by the subscribed event handler.
    publish_event(ImportCompletedEvent(
        import_batch_id=str(uuid4()),
        factory_id=factory_id,
        records_imported=len(df)
    ))

    return {
        "imported": len(df),
        "columns": list(df.columns),
        "message": f"✅ Successfully imported {len(df)} rows with mapping"
    }
