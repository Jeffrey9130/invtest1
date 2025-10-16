import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Badge } from '@/components/ui/badge';
import { Play } from 'lucide-react';

export default function SolveView() {
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<string>('');
  const [selectedAlgorithm, setSelectedAlgorithm] = useState<string>('baseline');
  const [solving, setSolving] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    loadScenarios();
  }, []);

  const loadScenarios = async () => {
    try {
      const data = await api.getScenarios();
      setScenarios(data);
      const defaultScenario = data.find((s: any) => s.is_default);
      if (defaultScenario) {
        setSelectedScenario(String(defaultScenario.id));
      } else if (data.length > 0) {
        setSelectedScenario(String(data[0].id));
      }
    } catch (err: any) {
      console.error('Error loading scenarios:', err);
    }
  };

  const handleSolve = async () => {
    if (!selectedScenario || !selectedAlgorithm) {
      setError('Please select both scenario and algorithm');
      return;
    }

    setSolving(true);
    setError('');
    setResult(null);

    try {
      const response = await api.executeSolve(selectedAlgorithm, parseInt(selectedScenario));
      setResult(response.result);
    } catch (err: any) {
      setError(err.message || 'Solve failed');
    } finally {
      setSolving(false);
    }
  };

  const algorithms = [
    { value: 'baseline', label: 'Baseline Cost Calculation', description: 'No transfers, calculate costs as-is' },
    { value: 'heuristic', label: 'Heuristic Algorithm', description: 'Fast greedy approach for good solutions' },
    { value: 'milp', label: 'Mathematical Programming (MILP)', description: 'Optimal solution using OR-Tools' },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Solve Configuration</h2>
        <p className="text-gray-600">Configure and execute allocation algorithms</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Select Parameter Scenario</CardTitle>
            <CardDescription>Choose the parameter configuration to use</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Select value={selectedScenario} onValueChange={setSelectedScenario}>
              <SelectTrigger>
                <SelectValue placeholder="Select scenario" />
              </SelectTrigger>
              <SelectContent>
                {scenarios.map(scenario => (
                  <SelectItem key={scenario.id} value={String(scenario.id)}>
                    {scenario.name} {scenario.is_default && '(Default)'}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            {selectedScenario && scenarios.find(s => s.id === parseInt(selectedScenario)) && (
              <div className="bg-gray-50 p-4 rounded-lg text-sm space-y-2">
                <p><strong>Description:</strong> {scenarios.find(s => s.id === parseInt(selectedScenario))?.description}</p>
                <p><strong>Service Level:</strong> {(scenarios.find(s => s.id === parseInt(selectedScenario))?.target_service_level * 100).toFixed(0)}%</p>
                <p><strong>Min Transfer:</strong> {scenarios.find(s => s.id === parseInt(selectedScenario))?.min_transfer_quantity} units</p>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Select Algorithm</CardTitle>
            <CardDescription>Choose the optimization algorithm</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Select value={selectedAlgorithm} onValueChange={setSelectedAlgorithm}>
              <SelectTrigger>
                <SelectValue placeholder="Select algorithm" />
              </SelectTrigger>
              <SelectContent>
                {algorithms.map(algo => (
                  <SelectItem key={algo.value} value={algo.value}>
                    {algo.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>

            {selectedAlgorithm && (
              <div className="bg-gray-50 p-4 rounded-lg text-sm">
                <p>{algorithms.find(a => a.value === selectedAlgorithm)?.description}</p>
              </div>
            )}

            <Button onClick={handleSolve} disabled={solving || !selectedScenario} className="w-full">
              <Play className="w-4 h-4 mr-2" />
              {solving ? 'Solving...' : 'Generate Allocation Plan'}
            </Button>
          </CardContent>
        </Card>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {result && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Solution Summary</CardTitle>
              <CardDescription>Algorithm: {selectedAlgorithm.toUpperCase()}</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">{result.total_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Total Cost</div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">{result.transport_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Transport Cost</div>
                </div>
                <div className="bg-red-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-red-600">{result.shortage_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Shortage Cost</div>
                </div>
                <div className="bg-yellow-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-yellow-600">{result.holding_cost.toFixed(2)}</div>
                  <div className="text-sm text-gray-600">Holding Cost</div>
                </div>
                <div className="bg-purple-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-purple-600">{(result.service_level * 100).toFixed(1)}%</div>
                  <div className="text-sm text-gray-600">Service Level</div>
                </div>
              </div>
            </CardContent>
          </Card>

          {result.transfer_plans && result.transfer_plans.length > 0 && (
            <Card>
              <CardHeader>
                <CardTitle>Transfer Plans</CardTitle>
                <CardDescription>{result.transfer_plans.length} transfers recommended</CardDescription>
              </CardHeader>
              <CardContent>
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
                      {result.transfer_plans.map((plan: any, idx: number) => (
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
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}
