import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { RefreshCw } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function WarehouseHealthView() {
  const [healthData, setHealthData] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const data = await api.getWarehouseHealth();
      setHealthData(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const getStatusBadge = (status: string) => {
    const variants: Record<string, any> = {
      normal: 'default',
      warning: 'secondary',
      danger: 'destructive',
    };
    const labels: Record<string, string> = {
      normal: '🟢 Normal',
      warning: '🟡 Warning',
      danger: '🔴 Danger',
    };
    return (
      <Badge variant={variants[status] || 'default'}>
        {labels[status] || status}
      </Badge>
    );
  };

  if (loading) {
    return (
      <Card>
        <CardContent className="p-8 text-center">
          <div>Loading health data...</div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">Warehouse Health Monitor</h2>
          <p className="text-gray-600">Real-time inventory health status across all warehouses</p>
        </div>
        <Button onClick={loadData} variant="outline" size="sm">
          <RefreshCw className="w-4 h-4 mr-2" />
          Refresh
        </Button>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      <Card>
        <CardHeader>
          <CardTitle>Health Calculation Formula</CardTitle>
          <CardDescription>
            Health Score = Risk SKU Ratio Score (40%) + Average Fulfillment Score (50%) + Capacity Utilization Score (10%)
          </CardDescription>
        </CardHeader>
        <CardContent className="text-sm text-gray-600 space-y-2">
          <p>• Risk SKU Ratio Score = (1 - Risk SKU Count / Total SKU Count) × 100 × 40%</p>
          <p>• Average Fulfillment Score = min(Average Fulfillment Rate, 1.0) × 100 × 50%</p>
          <p>• Capacity Utilization Score: ≤80%: 10%, 80-95%: scaled, &gt;95%: 0%</p>
          <p className="text-orange-600">⚠️ Empty warehouse: health score = 0 (Danger)</p>
          <p className="text-blue-600">💤 Idle warehouse (no demand): health score = 100 (Normal)</p>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {healthData.map((warehouse) => (
          <Card key={warehouse.warehouse_code}>
            <CardHeader>
              <div className="flex justify-between items-start">
                <div>
                  <CardTitle>{warehouse.warehouse_name}</CardTitle>
                  <CardDescription>{warehouse.warehouse_code}</CardDescription>
                </div>
                {getStatusBadge(warehouse.status)}
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="text-center py-4 border rounded-lg bg-gray-50">
                <div className="text-3xl font-bold text-blue-600">
                  {warehouse.health_score.toFixed(1)}
                </div>
                <div className="text-sm text-gray-600">Health Score</div>
              </div>

              {warehouse.is_empty && (
                <Alert variant="destructive">
                  <AlertDescription>⚠️ Empty Warehouse</AlertDescription>
                </Alert>
              )}

              {warehouse.is_idle && (
                <Alert>
                  <AlertDescription>💤 Idle Warehouse</AlertDescription>
                </Alert>
              )}

              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Risk SKU Score:</span>
                  <span className="font-medium">{warehouse.risk_sku_ratio_score.toFixed(1)}/40</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Fulfillment Score:</span>
                  <span className="font-medium">{warehouse.avg_fulfillment_score.toFixed(1)}/50</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Capacity Score:</span>
                  <span className="font-medium">{warehouse.capacity_utilization_score.toFixed(1)}/10</span>
                </div>
              </div>

              <div className="pt-4 border-t space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Risk SKUs:</span>
                  <span className="font-medium">{warehouse.risk_sku_count}/{warehouse.total_sku_count}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Avg Fulfillment:</span>
                  <span className="font-medium">{(warehouse.avg_fulfillment_rate * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Current Inventory:</span>
                  <span className="font-medium">{warehouse.current_inventory}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Total Demand:</span>
                  <span className="font-medium">{warehouse.total_demand}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Capacity Usage:</span>
                  <span className="font-medium">
                    {warehouse.current_inventory}/{warehouse.max_capacity}
                    {' '}({(warehouse.capacity_utilization * 100).toFixed(1)}%)
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
