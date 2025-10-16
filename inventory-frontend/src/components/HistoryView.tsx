import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { RefreshCw, Eye } from 'lucide-react';
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog';

export default function HistoryView() {
  const [history, setHistory] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedResult, setSelectedResult] = useState<any>(null);
  const [showDialog, setShowDialog] = useState(false);

  const loadHistory = async () => {
    setLoading(true);
    try {
      const data = await api.getSolveHistory();
      setHistory(data);
    } catch (err: any) {
      console.error('Error loading history:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const viewDetails = async (id: number) => {
    try {
      const result = await api.getSolveResult(id);
      setSelectedResult(result);
      setShowDialog(true);
    } catch (err: any) {
      console.error('Error loading result:', err);
    }
  };

  const algorithmLabels: Record<string, string> = {
    baseline: 'Baseline',
    heuristic: 'Heuristic',
    milp: 'MILP',
  };

  if (loading) {
    return (
      <Card>
        <CardContent className="p-8 text-center">
          <div>Loading history...</div>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold">Solve History</h2>
          <p className="text-gray-600">View past optimization results</p>
        </div>
        <Button onClick={loadHistory} variant="outline" size="sm">
          <RefreshCw className="w-4 h-4 mr-2" />
          Refresh
        </Button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {history.length === 0 ? (
          <Card>
            <CardContent className="p-8 text-center text-gray-500">
              No solve history yet. Run a solve to see results here.
            </CardContent>
          </Card>
        ) : (
          history.map((result) => (
            <Card key={result.id}>
              <CardHeader>
                <div className="flex justify-between items-start">
                  <div>
                    <CardTitle className="flex items-center gap-2">
                      Result #{result.id}
                      <Badge>{algorithmLabels[result.algorithm] || result.algorithm}</Badge>
                    </CardTitle>
                    <CardDescription>
                      {new Date(result.created_at).toLocaleString()}
                    </CardDescription>
                  </div>
                  <Button onClick={() => viewDetails(result.id)} size="sm">
                    <Eye className="w-4 h-4 mr-2" />
                    View Details
                  </Button>
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 lg:grid-cols-6 gap-4 text-sm">
                  <div>
                    <div className="text-gray-600">Total Cost</div>
                    <div className="font-semibold">{result.total_cost.toFixed(2)}</div>
                  </div>
                  <div>
                    <div className="text-gray-600">Transport</div>
                    <div className="font-semibold">{result.transport_cost.toFixed(2)}</div>
                  </div>
                  <div>
                    <div className="text-gray-600">Shortage</div>
                    <div className="font-semibold">{result.shortage_cost.toFixed(2)}</div>
                  </div>
                  <div>
                    <div className="text-gray-600">Holding</div>
                    <div className="font-semibold">{result.holding_cost.toFixed(2)}</div>
                  </div>
                  <div>
                    <div className="text-gray-600">Service Level</div>
                    <div className="font-semibold">{(result.service_level * 100).toFixed(1)}%</div>
                  </div>
                  <div>
                    <div className="text-gray-600">Exec Time</div>
                    <div className="font-semibold">{result.execution_time.toFixed(2)}s</div>
                  </div>
                </div>
              </CardContent>
            </Card>
          ))
        )}
      </div>

      <Dialog open={showDialog} onOpenChange={setShowDialog}>
        <DialogContent className="max-w-4xl max-h-screen overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Result Details #{selectedResult?.id}</DialogTitle>
            <DialogDescription>
              {selectedResult && new Date(selectedResult.created_at).toLocaleString()}
            </DialogDescription>
          </DialogHeader>

          {selectedResult && (
            <div className="space-y-6">
              <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">{selectedResult.total_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Total Cost</div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">{selectedResult.transport_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Transport</div>
                </div>
                <div className="bg-red-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-red-600">{selectedResult.shortage_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Shortage</div>
                </div>
                <div className="bg-yellow-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-yellow-600">{selectedResult.holding_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Holding</div>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">{(selectedResult.service_level * 100).toFixed(1)}%</div>
                  <div className="text-sm text-gray-600">Service Level</div>
                </div>
              </div>

              {selectedResult.transfer_plans && selectedResult.transfer_plans.length > 0 && (
                <div>
                  <h3 className="font-semibold mb-4">Transfer Plans ({selectedResult.transfer_plans.length})</h3>
                  <div className="overflow-x-auto">
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">SKU</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">From</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">To</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Quantity</th>
                          <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Cost</th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {selectedResult.transfer_plans.map((plan: any, idx: number) => (
                          <tr key={idx}>
                            <td className="px-4 py-3 whitespace-nowrap">
                              <Badge>{plan.sku_code}</Badge>
                            </td>
                            <td className="px-4 py-3 whitespace-nowrap">{plan.from_warehouse}</td>
                            <td className="px-4 py-3 whitespace-nowrap">{plan.to_warehouse}</td>
                            <td className="px-4 py-3 whitespace-nowrap font-medium">{plan.transfer_quantity}</td>
                            <td className="px-4 py-3 whitespace-nowrap">{plan.transport_cost.toFixed(2)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
