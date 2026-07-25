import React, { useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface ImportPreview {
  headers: string[];
  rows: Record<string, string>[];
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
}

interface ColumnMapping {
  source_column: string;
  target_field: string;
  is_mapped: boolean;
}

export default function ImportData() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [preview, setPreview] = useState<ImportPreview | null>(null);
  const [mappings, setMappings] = useState<ColumnMapping[]>([]);
  const [importing, setImporting] = useState(false);
  const [result, setResult] = useState<{ success: boolean; message: string } | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState('products');

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      setFile(e.target.files[0]);
      setPreview(null);
      setMappings([]);
      setResult(null);
    }
  };

  const handleDownloadTemplate = async () => {
    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/import/template?template_type=${selectedTemplate}`,
        {
          method: 'GET',
        }
      );
      
      if (!response.ok) {
        throw new Error('Failed to download template');
      }
      
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `template_${selectedTemplate}.xlsx`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setResult({
        success: false,
        message: err instanceof Error ? err.message : 'Failed to download template',
      });
    }
  };

  const handleUpload = useCallback(async () => {
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/import/preview?template_type=${selectedTemplate}`,
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error('Failed to preview file');
      }

      const data = await response.json();
      setPreview(data);
      
      // تهيئة الـ Column Mapping
      const initialMappings = data.headers.map((header: string) => ({
        source_column: header,
        target_field: '',
        is_mapped: false,
      }));
      setMappings(initialMappings);
    } catch (err) {
      setResult({
        success: false,
        message: err instanceof Error ? err.message : 'Upload failed',
      });
    } finally {
      setUploading(false);
    }
  }, [file, factoryId, selectedTemplate]);

  const handleMappingChange = (index: number, targetField: string) => {
    const newMappings = [...mappings];
    newMappings[index].target_field = targetField;
    newMappings[index].is_mapped = targetField !== '';
    setMappings(newMappings);
  };

  const handleImport = useCallback(async () => {
    if (!file) return;

    // التحقق من أن جميع الأعمدة مخصصة
    const unmapped = mappings.filter(m => !m.is_mapped);
    if (unmapped.length > 0) {
      setResult({
        success: false,
        message: `❌ Please map all columns. Unmapped: ${unmapped.map(m => m.source_column).join(', ')}`,
      });
      return;
    }

    setImporting(true);
    const formData = new FormData();
    formData.append('file', file);
    formData.append('mappings', JSON.stringify(mappings));

    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/import?template_type=${selectedTemplate}`,
        {
          method: 'POST',
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error('Failed to import data');
      }

      const data = await response.json();
      setResult({
        success: true,
        message: `✅ Successfully imported ${data.imported || 0} rows`,
      });
      setPreview(null);
      setFile(null);
      setMappings([]);
    } catch (err) {
      setResult({
        success: false,
        message: err instanceof Error ? err.message : 'Import failed',
      });
    } finally {
      setImporting(false);
    }
  }, [file, factoryId, mappings, selectedTemplate]);

  return (
    <div style={{ padding: '2rem', maxWidth: '1000px', margin: '0 auto' }}>
      <button
        style={{
          background: 'none',
          border: 'none',
          color: '#2563eb',
          cursor: 'pointer',
          fontSize: '1rem',
          marginBottom: '1.5rem'
        }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <h1 style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📥 Import Data</h1>
      <p style={{ color: '#64748b', marginBottom: '2rem' }}>
        Upload Excel or CSV files to import data into the system
      </p>

      {/* Template Selection */}
      <div style={{
        display: 'flex',
        gap: '1rem',
        alignItems: 'center',
        marginBottom: '1.5rem',
        flexWrap: 'wrap'
      }}>
        <label style={{ fontWeight: 'bold' }}>Select Template:</label>
        <select
          value={selectedTemplate}
          onChange={(e) => setSelectedTemplate(e.target.value)}
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '6px',
            border: '1px solid #e2e8f0',
            background: 'white',
            cursor: 'pointer'
          }}
        >
          <option value="products">📦 Products</option>
          <option value="customers">👤 Customers</option>
          <option value="suppliers">🏭 Suppliers</option>
          <option value="inventory">📊 Inventory</option>
          <option value="sales">📈 Sales Orders</option>
          <option value="production">🏭 Production Orders</option>
        </select>
        
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={handleDownloadTemplate}
        >
          📄 Download Template
        </button>
      </div>

      {/* Upload Area */}
      <div style={{
        border: '2px dashed #e2e8f0',
        borderRadius: '12px',
        padding: '2rem',
        textAlign: 'center',
        marginBottom: '2rem',
        background: '#fafafa'
      }}>
        <input
          type="file"
          accept=".xlsx,.xls,.csv"
          onChange={handleFileChange}
          style={{ marginBottom: '1rem' }}
        />
        {file && (
          <div style={{ marginTop: '0.5rem' }}>
            <p style={{ fontWeight: 'bold' }}>📄 {file.name}</p>
            <p style={{ fontSize: '0.875rem', color: '#64748b' }}>
              {(file.size / 1024).toFixed(1)} KB
            </p>
          </div>
        )}
        <button
          style={{
            padding: '0.75rem 2rem',
            background: file ? '#2563eb' : '#94a3b8',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: file ? 'pointer' : 'not-allowed',
            fontWeight: 'bold',
            marginTop: '1rem'
          }}
          onClick={handleUpload}
          disabled={!file || uploading}
        >
          {uploading ? '⏳ Previewing...' : '🔍 Preview Data'}
        </button>
      </div>

      {/* Result Messages */}
      {result && (
        <div style={{
          padding: '1rem',
          borderRadius: '8px',
          background: result.success ? '#dcfce7' : '#fee2e2',
          color: result.success ? '#166534' : '#991b1b',
          marginBottom: '1.5rem'
        }}>
          {result.message}
        </div>
      )}

      {/* Column Mapping */}
      {preview && mappings.length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3 style={{ marginBottom: '0.5rem' }}>🔗 Column Mapping</h3>
          <p style={{ fontSize: '0.875rem', color: '#64748b', marginBottom: '1rem' }}>
            Map columns from your file to system fields
          </p>
          
          <div style={{ overflowX: 'auto' }}>
            <table style={{
              width: '100%',
              borderCollapse: 'collapse',
              fontSize: '0.875rem'
            }}>
              <thead>
                <tr style={{ background: '#f1f5f9' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left', borderBottom: '2px solid #e2e8f0' }}>
                    Source Column
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', borderBottom: '2px solid #e2e8f0' }}>
                    Target Field
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', borderBottom: '2px solid #e2e8f0' }}>
                    Status
                  </th>
                </tr>
              </thead>
              <tbody>
                {mappings.map((mapping, index) => (
                  <tr key={index}>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>
                      {mapping.source_column}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <select
                        value={mapping.target_field}
                        onChange={(e) => handleMappingChange(index, e.target.value)}
                        style={{
                          padding: '0.25rem 0.5rem',
                          borderRadius: '4px',
                          border: '1px solid #e2e8f0',
                          width: '100%',
                          maxWidth: '250px'
                        }}
                      >
                        <option value="">-- Select Field --</option>
                        {selectedTemplate === 'products' && (
                          <>
                            <option value="product_code">Product Code</option>
                            <option value="product_name">Product Name</option>
                            <option value="category">Category</option>
                            <option value="unit">Unit</option>
                            <option value="weight">Weight</option>
                            <option value="cost">Cost</option>
                            <option value="price">Price</option>
                            <option value="status">Status</option>
                          </>
                        )}
                        {selectedTemplate === 'customers' && (
                          <>
                            <option value="customer_code">Customer Code</option>
                            <option value="customer_name">Customer Name</option>
                            <option value="email">Email</option>
                            <option value="phone">Phone</option>
                            <option value="address">Address</option>
                            <option value="city">City</option>
                            <option value="country">Country</option>
                          </>
                        )}
                        {selectedTemplate === 'suppliers' && (
                          <>
                            <option value="supplier_code">Supplier Code</option>
                            <option value="supplier_name">Supplier Name</option>
                            <option value="email">Email</option>
                            <option value="phone">Phone</option>
                            <option value="address">Address</option>
                            <option value="lead_time">Lead Time</option>
                            <option value="payment_terms">Payment Terms</option>
                          </>
                        )}
                        {selectedTemplate === 'inventory' && (
                          <>
                            <option value="product_code">Product Code</option>
                            <option value="warehouse">Warehouse</option>
                            <option value="quantity">Quantity</option>
                            <option value="unit">Unit</option>
                            <option value="reorder_level">Reorder Level</option>
                            <option value="safety_stock">Safety Stock</option>
                          </>
                        )}
                        {selectedTemplate === 'sales' && (
                          <>
                            <option value="order_number">Order Number</option>
                            <option value="customer_code">Customer Code</option>
                            <option value="product_code">Product Code</option>
                            <option value="quantity">Quantity</option>
                            <option value="unit_price">Unit Price</option>
                            <option value="order_date">Order Date</option>
                            <option value="delivery_date">Delivery Date</option>
                          </>
                        )}
                        {selectedTemplate === 'production' && (
                          <>
                            <option value="order_number">Order Number</option>
                            <option value="product_code">Product Code</option>
                            <option value="quantity">Quantity</option>
                            <option value="line">Production Line</option>
                            <option value="start_date">Start Date</option>
                            <option value="end_date">End Date</option>
                            <option value="status">Status</option>
                          </>
                        )}
                      </select>
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <span style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '999px',
                        fontSize: '0.75rem',
                        fontWeight: 'bold',
                        background: mapping.is_mapped ? '#dcfce7' : '#fee2e2',
                        color: mapping.is_mapped ? '#166534' : '#991b1b'
                      }}>
                        {mapping.is_mapped ? '✅ Mapped' : '⚠️ Required'}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Preview Data */}
          {preview.rows.length > 0 && (
            <div style={{ marginTop: '2rem' }}>
              <h4 style={{ marginBottom: '0.5rem' }}>📊 Data Preview</h4>
              <p style={{ fontSize: '0.875rem', color: '#64748b', marginBottom: '1rem' }}>
                {preview.total_rows} rows · {preview.valid_rows} valid · {preview.invalid_rows} invalid
              </p>
              <div style={{ overflowX: 'auto' }}>
                <table style={{
                  width: '100%',
                  borderCollapse: 'collapse',
                  fontSize: '0.875rem'
                }}>
                  <thead>
                    <tr style={{ background: '#f1f5f9' }}>
                      {preview.headers.map((header, idx) => (
                        <th key={idx} style={{
                          padding: '0.75rem',
                          textAlign: 'left',
                          borderBottom: '2px solid #e2e8f0'
                        }}>
                          {header}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {preview.rows.slice(0, 5).map((row, idx) => (
                      <tr key={idx}>
                        {preview.headers.map((header, colIdx) => (
                          <td key={colIdx} style={{
                            padding: '0.5rem 0.75rem',
                            borderBottom: '1px solid #e2e8f0'
                          }}>
                            {row[header] || '—'}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
                {preview.rows.length > 5 && (
                  <p style={{ fontSize: '0.875rem', color: '#64748b', marginTop: '0.5rem' }}>
                    + {preview.rows.length - 5} more rows
                  </p>
                )}
              </div>
            </div>
          )}

          <button
            style={{
              padding: '0.75rem 2rem',
              background: '#22c55e',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 'bold',
              marginTop: '1.5rem'
            }}
            onClick={handleImport}
            disabled={importing}
          >
            {importing ? '⏳ Importing...' : '✅ Confirm Import'}
          </button>
        </div>
      )}
    </div>
  );
}