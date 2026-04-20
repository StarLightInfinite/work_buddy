import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { 
  BarChart3, 
  Download, 
  Star, 
  MessageSquare, 
  Calendar,
  RefreshCw,
  TrendingUp
} from 'lucide-react';
import { usePlatformStats, triggerScrapeAll } from '@/hooks/useApi';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';

const PLATFORM_COLORS: Record<string, string> = {
  'huawei': 'bg-red-500',
  'honor': 'bg-blue-500',
  '4399': 'bg-orange-500',
  'jiuyou': 'bg-green-500',
  'xiaomi': 'bg-yellow-500',
  'vivo': 'bg-purple-500',
};

const PLATFORM_NAMES: Record<string, string> = {
  'huawei': '华为应用市场',
  'honor': '荣耀游戏中心',
  '4399': '4399游戏盒',
  'jiuyou': '九游',
  'xiaomi': '小米游戏中心',
  'vivo': 'VIVO游戏中心',
};

export function Dashboard() {
  const { stats, loading, refetch } = usePlatformStats();
  const [scraping, setScraping] = useState(false);

  const handleScrapeAll = async () => {
    setScraping(true);
    try {
      await triggerScrapeAll();
      await refetch();
    } catch (err) {
      console.error('Scrape failed:', err);
    } finally {
      setScraping(false);
    }
  };

  const totalGames = stats.reduce((sum, s) => sum + s.game_count, 0);

  return (
    <div className="space-y-6">
      {/* 顶部统计卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-blue-500/10 to-purple-500/10 border-blue-500/20">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              监控平台数
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className="text-3xl font-bold">{stats.length}</span>
              <BarChart3 className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-green-500/10 to-emerald-500/10 border-green-500/20">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              数据记录总数
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className="text-3xl font-bold">{totalGames}</span>
              <TrendingUp className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-yellow-500/10 to-orange-500/10 border-yellow-500/20">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              今日采集
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className="text-3xl font-bold">
                {stats.filter(s => {
                  if (!s.latest_collection) return false;
                  const date = new Date(s.latest_collection);
                  const today = new Date();
                  return date.toDateString() === today.toDateString();
                }).length}
              </span>
              <Calendar className="h-8 w-8 text-yellow-500" />
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-purple-500/10 to-pink-500/10 border-purple-500/20">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              操作
            </CardTitle>
          </CardHeader>
          <CardContent>
            <Button 
              onClick={handleScrapeAll} 
              disabled={scraping}
              className="w-full"
            >
              <RefreshCw className={`mr-2 h-4 w-4 ${scraping ? 'animate-spin' : ''}`} />
              {scraping ? '采集中...' : '立即采集'}
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* 平台状态 */}
      <Card>
        <CardHeader>
          <CardTitle>平台采集状态</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {stats.map((stat) => (
              <div 
                key={stat.platform}
                className="flex items-center justify-between p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors"
              >
                <div className="flex items-center gap-3">
                  <div className={`w-3 h-3 rounded-full ${PLATFORM_COLORS[stat.platform] || 'bg-gray-500'}`} />
                  <div>
                    <p className="font-medium">{PLATFORM_NAMES[stat.platform] || stat.platform}</p>
                    <p className="text-sm text-muted-foreground">
                      {stat.game_count} 条记录
                    </p>
                  </div>
                </div>
                <div className="text-right">
                  <Badge variant={stat.latest_collection ? "default" : "secondary"}>
                    {stat.latest_collection 
                      ? format(new Date(stat.latest_collection), 'MM-dd HH:mm', { locale: zhCN })
                      : '未采集'
                    }
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
