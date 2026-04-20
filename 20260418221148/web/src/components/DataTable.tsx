import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Download, Star, MessageSquare, Users, Calendar } from 'lucide-react';
import { useGameData, usePlatforms } from '@/hooks/useApi';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';

const PLATFORM_NAMES: Record<string, string> = {
  'huawei': '华为',
  'honor': '荣耀',
  '4399': '4399',
  'jiuyou': '九游',
  'xiaomi': '小米',
  'vivo': 'VIVO',
};

export function DataTable() {
  const { platforms } = usePlatforms();
  const [filters, setFilters] = useState({
    platform: '',
    start_date: '',
    end_date: '',
  });

  const { data, loading } = useGameData({
    platform: filters.platform || undefined,
    start_date: filters.start_date || undefined,
    end_date: filters.end_date || undefined,
    limit: 100,
  });

  const formatNumber = (num: number | null) => {
    if (num === null) return '-';
    if (num >= 10000) return `${(num / 10000).toFixed(1)}万`;
    return num.toLocaleString();
  };

  return (
    <Card>
      <CardHeader>
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <CardTitle>数据明细</CardTitle>
          <div className="flex flex-wrap gap-2">
            <Select 
              value={filters.platform} 
              onValueChange={(v) => setFilters(f => ({ ...f, platform: v }))}
            >
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="选择平台" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="">全部平台</SelectItem>
                {platforms.map(p => (
                  <SelectItem key={p} value={p}>{PLATFORM_NAMES[p] || p}</SelectItem>
                ))}
              </SelectContent>
            </Select>

            <Input
              type="date"
              value={filters.start_date}
              onChange={(e) => setFilters(f => ({ ...f, start_date: e.target.value }))}
              className="w-[140px]"
              placeholder="开始日期"
            />

            <Input
              type="date"
              value={filters.end_date}
              onChange={(e) => setFilters(f => ({ ...f, end_date: e.target.value }))}
              className="w-[140px]"
              placeholder="结束日期"
            />

            <Button variant="outline" size="icon">
              <Download className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>平台</TableHead>
                <TableHead>游戏名称</TableHead>
                <TableHead className="text-right">
                  <div className="flex items-center justify-end gap-1">
                    <Users className="h-3 w-3" />
                    预约/下载
                  </div>
                </TableHead>
                <TableHead className="text-right">
                  <div className="flex items-center justify-end gap-1">
                    <Star className="h-3 w-3" />
                    评分
                  </div>
                </TableHead>
                <TableHead>大小</TableHead>
                <TableHead className="text-right">
                  <div className="flex items-center justify-end gap-1">
                    <MessageSquare className="h-3 w-3" />
                    评论
                  </div>
                </TableHead>
                <TableHead>
                  <div className="flex items-center gap-1">
                    <Calendar className="h-3 w-3" />
                    采集时间
                  </div>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {loading ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-8">
                    加载中...
                  </TableCell>
                </TableRow>
              ) : data.length === 0 ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-8 text-muted-foreground">
                    暂无数据
                  </TableCell>
                </TableRow>
              ) : (
                data.map((item: any) => (
                  <TableRow key={item.id}>
                    <TableCell>
                      <Badge variant="outline">
                        {PLATFORM_NAMES[item.platform] || item.platform}
                      </Badge>
                    </TableCell>
                    <TableCell className="font-medium">
                      {item.game_name || item.game_id}
                    </TableCell>
                    <TableCell className="text-right">
                      {item.reserve_count ? (
                        <span className="text-blue-500">{formatNumber(item.reserve_count)} 预约</span>
                      ) : item.download_count ? (
                        <span className="text-green-500">{formatNumber(item.download_count)} 下载</span>
                      ) : (
                        '-'
                      )}
                    </TableCell>
                    <TableCell className="text-right">
                      {item.rating ? (
                        <div className="flex items-center justify-end gap-1">
                          <Star className="h-3 w-3 text-yellow-500 fill-yellow-500" />
                          {item.rating.toFixed(1)}
                        </div>
                      ) : (
                        '-'
                      )}
                    </TableCell>
                    <TableCell>{item.game_size || '-'}</TableCell>
                    <TableCell className="text-right">
                      {formatNumber(item.comment_count)}
                    </TableCell>
                    <TableCell className="text-muted-foreground text-sm">
                      {format(new Date(item.collection_time), 'yyyy-MM-dd HH:mm', { locale: zhCN })}
                    </TableCell>
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}
