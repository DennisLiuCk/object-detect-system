import { useEffect, useRef, useState } from 'react';

/**
 * WebSocket Hook for video streaming
 */
export function useWebSocket(url) {
  const [isConnected, setIsConnected] = useState(false);
  const [latency, setLatency] = useState(0);
  const wsRef = useRef(null);
  const canvasRef = useRef(null);
  const lastFrameTimeRef = useRef(Date.now());

  useEffect(() => {
    let reconnectTimeout;

    const connect = () => {
      try {
        const ws = new WebSocket(url);
        wsRef.current = ws;

        ws.onopen = () => {
          console.log('✓ WebSocket 已連線');
          setIsConnected(true);
        };

        ws.onmessage = async (event) => {
          if (event.data instanceof Blob) {
            // 計算延遲
            const now = Date.now();
            const timeDiff = now - lastFrameTimeRef.current;
            setLatency(timeDiff);
            lastFrameTimeRef.current = now;

            // 渲染影像
            const imageBitmap = await createImageBitmap(event.data);
            const canvas = canvasRef.current;
            if (canvas) {
              const ctx = canvas.getContext('2d');
              canvas.width = imageBitmap.width;
              canvas.height = imageBitmap.height;
              ctx.drawImage(imageBitmap, 0, 0);
            }
          }
        };

        ws.onerror = (error) => {
          console.error('WebSocket 錯誤:', error);
        };

        ws.onclose = () => {
          console.log('✗ WebSocket 已斷線');
          setIsConnected(false);

          // 自動重連（5 秒後）
          reconnectTimeout = setTimeout(() => {
            console.log('嘗試重新連線...');
            connect();
          }, 5000);
        };
      } catch (error) {
        console.error('連線失敗:', error);
      }
    };

    connect();

    return () => {
      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [url]);

  return { isConnected, latency, canvasRef };
}
