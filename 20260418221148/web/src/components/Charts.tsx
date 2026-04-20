import { useMemo } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useGameData } from '@/hooks/useApi';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { format, parseISO } from 'date-fns';
import { zhCN } from 'date-fns/locale';

const PLATFORM_COLORS = {
  'huawei': '#ef4444',
  'honor': '#3b82f6',
  '4399': '#f97316',
  'jiuyou': '#22c55e',
  'xiaomi': '#eab308',
  'vivo': '#a855f7',
};

const PLATFORM_NAMES: Record<string, string> = {
  'huawei': '华为',
  'honor': '荣耀',
  '4399': '4399',
  'jiuyou': '九游',
  'xiaomi': '小米',
  'vivo': 'VIVO',
};

export function Charts() {
  const { data, loading } = useGameData({ limit: 1000 });

  // 按平台和日期聚合数据
  const chartData = useMemo(() => {
    if (!data.length) return [];

    const grouped: Record<string, Record<string, any>> = {};
    
    data.forEach((item: any) => {
      const date = format(parseISO(item.collection_time), 'MM-dd');
      if (!grouped[date]) grouped[date] = { date };
      
      const platform = item.platform;
      if (!grouped[date][platform]) {
        grouped[date][platform] = {
          download: 0,
          reserve: 0,
          rating: 0,
          ratingCount: 0,
        };
      }
      
      if (item.download_count) {
        grouped[date][platform].download += item.download_count;
      }
      if (item.reserve_count) {
        grouped[date][platform].reserve += item.reserve_count;
      }
      if (item.rating) {
        grouped[date][platform].rating += item.rating;
        grouped[date][platform].ratingCount += 1;
      }
    });

    return Object.values(grouped).map((d: any) => {
      const result: any = { date: d.date };
      Object.keys(PLATFORM_NAMES).forEach(platform => {
        if (d[platform]) {
          result[`${platform}_download`] = d[platform].download;
          result[`${platform}_reserve`] = d[platform].reserve;
          result[`${platform}_rating`] = d[platform].ratingCount > 0 
            ? (d[platform].rating / d[platform].ratingCount).toFixed(1) 
            : 0;
        }
      });
      return result;
    }).reverse();
  }, [data]);

  // 平台分布数据
  const platformDistribution = useMemo(() => {
    if (!data.length) return [];
    
    const counts: Record<string, number> = {};
    data.forEach((item: any) => {
      counts[item.platform] = (counts[item.platform] || 0) + 1;
    });
    
    return Object.entries(counts).map(([platform, count]) => ({
      name: PLATFORM_NAMES[platform] || platform,
      value: count,
      color: PLATFORM_COLORS[platform as keyof typeof PLATFORM_COLORS] || '#8884d8',
    }));
  }, [data]);

  if (loading) {
    return (
      <Card>
        <CardContent className="py-12 text-center text-muted-foreground">
          加载图表数据...
        </CardContent>
      </Card>
    );
  }

  if (!data.length) {
    return (
      <Card>
        <CardContent className="py-12 text-center text-muted-foreground">
          暂无数据，请先执行数据采集
        </CardContent>
      </Card>
    );
  }

  return (
    <Tabs defaultValue="trend" className="space-y-4">
      <TabsList className="grid w-full grid-cols-3 lg:w-[400px]">
        <TabsTrigger value="trend">趋势分析</TabsTrigger>
        <TabsTrigger value="platform">平台对比</TabsTrigger>
        <TabsTrigger value="distribution">数据分布</TabsTrigger>
      </TabsList>

      <TabsContent value="trend" className="space-y-4">
        <Card>
          <CardHeader>
            <CardTitle>下载/预约趋势</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Legend />
                {Object.keys(PLATFORM_NAMES).map(platform => (
                  <Line
                    key={platform}
                    type="monotone"
                    dataKey={`${platform}_download`}
                    name={`${PLATFORM_NAMES[platform]}下载`}
                    stroke={PLATFORM_COLORS[platform as keyof typeof PLATFORM_COLORS]}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>评分趋势</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" stroke="#64748b" />
                <YAxis domain={[0, 5]} stroke="#64748b" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Legend />
                {Object.keys(PLATFORM_NAMES).map(platform => (
                  <Line
                    key={platform}
                    type="monotone"
                    dataKey={`${platform}_rating`}
                    name={`${PLATFORM_NAMES[platform]}评分`}
                    stroke={PLATFORM_COLORS[platform as keyof typeof PLATFORM_COLORS]}
                    strokeWidth={2}
                    dot={false}
                  />
                ))}
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="platform" className="space-y-4">
        <Card>
          <CardHeader>
            <CardTitle>平台数据量对比</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={platformDistribution}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="name" stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
                <Bar dataKey="value" name="数据条数">
                  {platformDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </TabsContent>

      <TabsContent value="distribution" className="space-y-4">
        <Card>
          <CardHeader>
            <CardTitle>平台数据占比</CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={platformDistribution}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {platformDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1e293b', 
                    border: '1px solid #334155',
                    borderRadius: '8px'
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </TabsContent>
    </Tabs>
  );
}
