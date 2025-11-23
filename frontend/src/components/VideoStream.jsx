import React from 'react';
import { Video, Wifi, WifiOff } from 'lucide-react';
import { useWebSocket } from '../hooks/useWebSocket';

const WS_URL = 'ws://localhost:8000/api/ws/stream';

export default function VideoStream({ onStatsUpdate }) {
  const { isConnected, latency, canvasRef } = useWebSocket(WS_URL);

  return (
    <div className="bg-slate-800 rounded-lg shadow-xl p-6">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Video className="w-6 h-6 text-blue-400" />
          <h2 className="text-xl font-bold text-white">即時影像</h2>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            {isConnected ? (
              <Wifi className="w-5 h-5 text-green-400" />
            ) : (
              <WifiOff className="w-5 h-5 text-red-400" />
            )}
            <span className={`text-sm ${isConnected ? 'text-green-400' : 'text-red-400'}`}>
              {isConnected ? '已連線' : '未連線'}
            </span>
          </div>
          <div className="text-sm text-gray-400">
            延遲: <span className="text-white font-mono">{latency}ms</span>
          </div>
        </div>
      </div>

      <div className="relative bg-black rounded-lg overflow-hidden" style={{ aspectRatio: '4/3' }}>
        <canvas
          ref={canvasRef}
          className="w-full h-full object-contain"
          style={{ maxHeight: '600px' }}
        />
        {!isConnected && (
          <div className="absolute inset-0 flex items-center justify-center bg-slate-900 bg-opacity-80">
            <div className="text-center">
              <WifiOff className="w-16 h-16 text-gray-500 mx-auto mb-4" />
              <p className="text-gray-400">正在連線至串流伺服器...</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
