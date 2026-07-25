import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import LoginPage from './pages/LoginPage';
import FactoryHub from './pages/FactoryHub';
import FactoryWorkspace from './pages/FactoryWorkspace';
import FactoryDashboard from './pages/FactoryDashboard';
import ImportData from './pages/ImportData';
import OperationalModelPage from './pages/OperationalModel';
import RulesEnginePage from './pages/RulesEngine';
import DecisionEnginePage from './pages/DecisionEngine';
import AIAdvisor from './pages/AIAdvisor';
import InventoryPage from './pages/Inventory';
import ProductionPage from './pages/Production';
import SalesPage from './pages/Sales';
import PurchasingPage from './pages/Purchasing';
import MaintenancePage from './pages/Maintenance';
import ReportsPage from './pages/Reports';
import AdvancedReportsPage from './pages/AdvancedReports';
import AlertsPage from './pages/AlertsPage';
import AuditPage from './pages/AuditPage';
import MasterDataPage from './pages/MasterData';

const queryClient = new QueryClient();

function AppContent() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/" element={<ProtectedRoute><FactoryHub /></ProtectedRoute>} />
      <Route path="/factory/:factoryId" element={<ProtectedRoute><FactoryWorkspace /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/dashboard" element={<ProtectedRoute><FactoryDashboard /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/import" element={<ProtectedRoute><ImportData /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/operational-model" element={<ProtectedRoute><OperationalModelPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/rules" element={<ProtectedRoute><RulesEnginePage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/decisions" element={<ProtectedRoute><DecisionEnginePage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/ai-advisor" element={<ProtectedRoute><AIAdvisor /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/inventory" element={<ProtectedRoute><InventoryPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/production" element={<ProtectedRoute><ProductionPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/sales" element={<ProtectedRoute><SalesPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/purchasing" element={<ProtectedRoute><PurchasingPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/maintenance" element={<ProtectedRoute><MaintenancePage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/reports" element={<ProtectedRoute><ReportsPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/advanced-reports" element={<ProtectedRoute><AdvancedReportsPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/alerts" element={<ProtectedRoute><AlertsPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/master-data" element={<ProtectedRoute><MasterDataPage /></ProtectedRoute>} />
      <Route path="/factory/:factoryId/audit" element={<ProtectedRoute><AuditPage /></ProtectedRoute>} />
    </Routes>
  );
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <AppContent />
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}