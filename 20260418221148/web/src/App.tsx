import { Dashboard } from '@/components/Dashboard';
import { DataTable } from '@/components/DataTable';
import { Charts } from '@/components/Charts';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { BarChart3, Table, LayoutDashboard } from 'lucide-react';

function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-slate-800 to-slate-900">
      {/* Header */}
      <header className="border-b border-slate-700/50 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
                <BarChart3 className="h-6 w-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">游戏平台数据监控</h1>
                <p className="text-xs text-slate-400">渠道商务部数据采集系统</p>
              </div>
            </div>
            <div className="text-sm text-slate-400">
              数据来源: 华为 / 荣耀 / 4399 / 九游 / 小米 / VIVO
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-6">
        <Tabs defaultValue="dashboard" className="space-y-6">
          <TabsList className="bg-slate-800/50 border border-slate-700/50">
            <TabsTrigger value="dashboard" className="data-[state=active]:bg-slate-700">
              <LayoutDashboard className="h-4 w-4 mr-2" />
              仪表板
            </TabsTrigger>
            <TabsTrigger value="charts" className="data-[state=active]:bg-slate-700">
              <BarChart3 className="h-4 w-4 mr-2" />
              图表分析
            </TabsTrigger>
            <TabsTrigger value="table" className="data-[state=active]:bg-slate-700">
              <Table className="h-4 w-4 mr-2" />
              数据明细
            </TabsTrigger>
          </TabsList>

          <TabsContent value="dashboard" className="space-y-6">
            <Dashboard />
          </TabsContent>

          <TabsContent value="charts" className="space-y-6">
            <Charts />
          </TabsContent>

          <TabsContent value="table" className="space-y-6">
            <DataTable />
          </TabsContent>
        </Tabs>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-700/50 mt-12">
        <div className="container mx-auto px-4 py-6">
          <div className="text-center text-sm text-slate-500">
            游戏平台数据采集与可视化系统 © 2026
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
