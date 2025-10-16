import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { LogOut, Activity, Database, Settings, History } from 'lucide-react';
import WarehouseHealthView from '../components/WarehouseHealthView';
import DataManagementView from '../components/DataManagementView';
import SolveView from '../components/SolveView';
import HistoryView from '../components/HistoryView';

interface DashboardProps {
  user: any;
  onLogout: () => void;
}

export default function Dashboard({ user, onLogout }: DashboardProps) {
  const [activeTab, setActiveTab] = useState('health');

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Inventory Allocation Assistant</h1>
              <p className="text-sm text-gray-600">
                Welcome, {user.email} ({user.role})
              </p>
            </div>
            <Button onClick={onLogout} variant="outline" size="sm">
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4 mb-8">
            <TabsTrigger value="health" className="flex items-center">
              <Activity className="w-4 h-4 mr-2" />
              Health Monitor
            </TabsTrigger>
            <TabsTrigger value="data" className="flex items-center">
              <Database className="w-4 h-4 mr-2" />
              Data Management
            </TabsTrigger>
            <TabsTrigger value="solve" className="flex items-center">
              <Settings className="w-4 h-4 mr-2" />
              Solve
            </TabsTrigger>
            <TabsTrigger value="history" className="flex items-center">
              <History className="w-4 h-4 mr-2" />
              History
            </TabsTrigger>
          </TabsList>

          <TabsContent value="health">
            <WarehouseHealthView />
          </TabsContent>

          <TabsContent value="data">
            <DataManagementView userRole={user.role} />
          </TabsContent>

          <TabsContent value="solve">
            <SolveView />
          </TabsContent>

          <TabsContent value="history">
            <HistoryView />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
