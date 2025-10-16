import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Input } from '@/components/ui/input';
import { Upload, Download, RefreshCw } from 'lucide-react';

interface DataManagementViewProps {
  userRole: string;
}

export default function DataManagementView({ userRole }: DataManagementViewProps) {
  const [activeDataTab, setActiveDataTab] = useState('sku');
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [uploadMessage, setUploadMessage] = useState('');
  const [data, setData] = useState<Record<string, any>>({});
  const [loading, setLoading] = useState(false);

  const dataTypes = [
    { key: 'sku', label: 'SKU Master Data', api: () => api.getSKUMaster() },
    { key: 'warehouse', label: 'Warehouse Master Data', api: () => api.getWarehouseMaster() },
    { key: 'inventory', label: 'Current Inventory', api: () => api.getCurrentInventory() },
    { key: 'demand', label: 'Demand Forecast', api: () => api.getDemandForecast() },
    { key: 'transport', label: 'Transport Cost', api: () => api.getTransportCost() },
    { key: 'holding', label: 'Holding Cost', api: () => api.getHoldingCost() },
    { key: 'shortage', label: 'Shortage Cost', api: () => api.getShortageCost() },
    { key: 'capacity', label: 'Warehouse Capacity', api: () => api.getWarehouseCapacity() },
  ];

  const loadData = async (type: string, apiCall: () => Promise<any>) => {
    setLoading(true);
    try {
      const result = await apiCall();
      setData(prev => ({ ...prev, [type]: result.data || [] }));
    } catch (err: any) {
      console.error(`Error loading ${type}:`, err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    dataTypes.forEach(dt => loadData(dt.key, dt.api));
  }, []);

  const handleUpload = async () => {
    if (!uploadFile) return;

    setUploading(true);
    setUploadMessage('');

    try {
      await api.uploadData(uploadFile);
      setUploadMessage('Data uploaded successfully!');
      dataTypes.forEach(dt => loadData(dt.key, dt.api));
      setUploadFile(null);
    } catch (err: any) {
      setUploadMessage(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  const renderTable = (items: any[]) => {
    if (!items || items.length === 0) {
      return <div className="text-center text-gray-500 py-8">No data available</div>;
    }

    const columns = Object.keys(items[0]).filter(k => !k.includes('_at'));

    return (
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {columns.map(col => (
                <th key={col} className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  {col.replace(/_/g, ' ')}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="bg-white divide-y divide-gray-200">
            {items.map((item, idx) => (
              <tr key={idx} className="hover:bg-gray-50">
                {columns.map(col => (
                  <td key={col} className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                    {typeof item[col] === 'number' ? item[col].toFixed(2) : String(item[col] || '-')}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Data Management Center</h2>
        <p className="text-gray-600">View and manage inventory data across all tables</p>
      </div>

      {userRole === 'admin' && (
        <Card>
          <CardHeader>
            <CardTitle>Upload Data</CardTitle>
            <CardDescription>Upload Excel file to update inventory data</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex gap-4">
              <Input
                type="file"
                accept=".xlsx"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
              />
              <Button onClick={handleUpload} disabled={!uploadFile || uploading}>
                <Upload className="w-4 h-4 mr-2" />
                {uploading ? 'Uploading...' : 'Upload'}
              </Button>
              <Button variant="outline" onClick={() => window.open(`${import.meta.env.VITE_API_URL}/api/data/download-template`, '_blank')}>
                <Download className="w-4 h-4 mr-2" />
                Download Template
              </Button>
            </div>
            {uploadMessage && (
              <Alert variant={uploadMessage.includes('success') ? 'default' : 'destructive'}>
                <AlertDescription>{uploadMessage}</AlertDescription>
              </Alert>
            )}
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="pt-6">
          <Tabs value={activeDataTab} onValueChange={setActiveDataTab}>
            <div className="flex justify-between items-center mb-4">
              <TabsList className="grid grid-cols-4 lg:grid-cols-8">
                {dataTypes.map(dt => (
                  <TabsTrigger key={dt.key} value={dt.key}>{dt.label.split(' ')[0]}</TabsTrigger>
                ))}
              </TabsList>
              <Button onClick={() => dataTypes.forEach(dt => loadData(dt.key, dt.api))} variant="outline" size="sm">
                <RefreshCw className="w-4 h-4 mr-2" />
                Refresh
              </Button>
            </div>

            {dataTypes.map(dt => (
              <TabsContent key={dt.key} value={dt.key}>
                <div className="mb-4">
                  <h3 className="text-lg font-semibold">{dt.label}</h3>
                  <p className="text-sm text-gray-600">
                    Total Records: {data[dt.key]?.length || 0}
                  </p>
                </div>
                {loading ? (
                  <div className="text-center py-8">Loading...</div>
                ) : (
                  renderTable(data[dt.key] || [])
                )}
              </TabsContent>
            ))}
          </Tabs>
        </CardContent>
      </Card>

      <div className="flex gap-4">
        <Button variant="outline" onClick={() => window.open(`${import.meta.env.VITE_API_URL}/api/data/export-all`, '_blank')}>
          <Download className="w-4 h-4 mr-2" />
          Export All Data
        </Button>
      </div>
    </div>
  );
}
