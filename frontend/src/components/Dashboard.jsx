import React, { useEffect, useState } from 'react';
import { BarChart, Bar, PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { Activity, TrendingUp, Clock } from 'lucide-react';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316'];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [history, setHistory] = useState(null);

  useEffect(() => {
    // 定期獲取統計資料
    const fetchStats = async () => {
      try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        setStats(data);
      } catch (error) {
        console.error('獲取統計資料失敗:', error);
      }
    };

    const fetchHistory = async () => {
      try {
        const response = await fetch('/api/history/summary?hours=24');
        const data = await response.json();
        setHistory(data);
      } catch (error) {
        console.error('獲取歷史資料失敗:', error);
      }
    };

    // 初始載入
    fetchStats();
    fetchHistory();

    // 每 2 秒更新統計資料
    const statsInterval = setInterval(fetchStats, 2000);

    // 每 30 秒更新歷史資料
    const historyInterval = setInterval(fetchHistory, 30000);

    return () => {
      clearInterval(statsInterval);
      clearInterval(historyInterval);
    };
  }, []);

  // 準備圓餅圖資料（當前偵測分佈）
  const pieData = stats?.stats
    ? Object.entries(stats.stats).map(([name, data]) => ({
        name,
        value: data.count,
      }))
    : [];

  // 準備長條圖資料（歷史統計）
  const barData = history?.class_stats
    ? Object.entries(history.class_stats).map(([name, data]) => ({
        name,
        總數量: data.total_count,
        平均信心度: (data.avg_confidence * 100).toFixed(1),
      }))
    : [];

  return (
    <div className="space-y-6">
      {/* 系統狀態卡片 */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatCard
          icon={<Activity className="w-6 h-6" />}
          title="即時 FPS"
          value={stats?.fps?.toFixed(1) || '0'}
          color="blue"
        />
        <StatCard
          icon={<TrendingUp className="w-6 h-6" />}
          title="偵測物件數"
          value={stats?.detections?.length || 0}
          color="green"
        />
        <StatCard
          icon={<Clock className="w-6 h-6" />}
          title="活躍連線"
          value={stats?.active_connections || 0}
          color="purple"
        />
      </div>

      {/* 圖表區域 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* 即時偵測分佈（圓餅圖） */}
        <div className="bg-slate-800 rounded-lg shadow-xl p-6">
          <h3 className="text-lg font-bold text-white mb-4">即時偵測分佈</h3>
          {pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} (${(percent * 100).toFixed(0)}%)`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[300px] flex items-center justify-center text-gray-400">
              暫無偵測資料
            </div>
          )}
        </div>

        {/* 24 小時統計（長條圖） */}
        <div className="bg-slate-800 rounded-lg shadow-xl p-6">
          <h3 className="text-lg font-bold text-white mb-4">24 小時統計</h3>
          {barData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={barData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="name" stroke="#9ca3af" />
                <YAxis stroke="#9ca3af" />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1e293b', border: 'none' }}
                  labelStyle={{ color: '#fff' }}
                />
                <Legend />
                <Bar dataKey="總數量" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-[300px] flex items-center justify-center text-gray-400">
              暫無歷史資料
            </div>
          )}
        </div>
      </div>

      {/* 偵測詳情列表 */}
      {stats?.detections && stats.detections.length > 0 && (
        <div className="bg-slate-800 rounded-lg shadow-xl p-6">
          <h3 className="text-lg font-bold text-white mb-4">當前偵測物件</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left">
              <thead className="text-sm text-gray-400 border-b border-slate-700">
                <tr>
                  <th className="pb-3">類別</th>
                  <th className="pb-3">信心度</th>
                  <th className="pb-3">位置</th>
                </tr>
              </thead>
              <tbody className="text-sm">
                {stats.detections.map((det, idx) => (
                  <tr key={idx} className="border-b border-slate-700 last:border-0">
                    <td className="py-3 text-blue-400 font-medium">{det.class_zh}</td>
                    <td className="py-3">
                      <span className="text-green-400">{(det.confidence * 100).toFixed(1)}%</span>
                    </td>
                    <td className="py-3 text-gray-400 font-mono text-xs">
                      [{det.bbox.join(', ')}]
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ icon, title, value, color }) {
  const colorClasses = {
    blue: 'bg-blue-500/10 text-blue-400',
    green: 'bg-green-500/10 text-green-400',
    purple: 'bg-purple-500/10 text-purple-400',
  };

  return (
    <div className="bg-slate-800 rounded-lg shadow-xl p-6">
      <div className="flex items-center gap-4">
        <div className={`p-3 rounded-lg ${colorClasses[color]}`}>
          {icon}
        </div>
        <div>
          <p className="text-sm text-gray-400">{title}</p>
          <p className="text-2xl font-bold text-white">{value}</p>
        </div>
      </div>
    </div>
  );
}
