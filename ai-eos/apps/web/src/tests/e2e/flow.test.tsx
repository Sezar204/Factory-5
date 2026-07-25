import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { App } from '../../App';

// Mock API responses
jest.mock('../../api/client');

describe('AI-EOS Integration Flow', () => {
  it('should navigate from Factory Hub to Workspace', async () => {
    render(<BrowserRouter><App /></BrowserRouter>);
    
    // Login
    await waitFor(() => {
      fireEvent.change(screen.getByPlaceholderText('Username'), {
        target: { value: 'admin' }
      });
      fireEvent.change(screen.getByPlaceholderText('Password'), {
        target: { value: 'admin123' }
      });
      fireEvent.click(screen.getByText('Login'));
    });
    
    // Wait for Factory Hub
    await waitFor(() => {
      expect(screen.getByText('Factory Hub')).toBeInTheDocument();
    });
    
    // Click on factory
    fireEvent.click(screen.getByText('Ice Cream Factory 1'));
    
    // Verify workspace
    await waitFor(() => {
      expect(screen.getByText('Factory Modules')).toBeInTheDocument();
      expect(screen.getByText('📊 Dashboard')).toBeInTheDocument();
    });
  });
});