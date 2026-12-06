import { useState, useRef } from "react";
import { Camera, Upload, X, RotateCw, ZoomIn, ZoomOut, Move, Check, RefreshCw } from "lucide-react";

interface FaceCaptureProps {
  onComplete: (textureUrl: string, adjustments: FaceAdjustments) => void;
  onCancel: () => void;
}

export interface FaceAdjustments {
  offsetX: number; // -1 to 1
  offsetY: number; // -1 to 1
  scale: number;   // 0.5 to 2
  rotation: number; // degrees
}

export function FaceCapture({ onComplete, onCancel }: FaceCaptureProps) {
  const [imageUrl, setImageUrl] = useState<string | null>(null);
  const [adjustments, setAdjustments] = useState<FaceAdjustments>({ offsetX: 0, offsetY: 0, scale: 1, rotation: 0 });
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const fileInputRef = useRef<HTMLInputElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [cameraActive, setCameraActive] = useState(false);
  const [stream, setStream] = useState<MediaStream | null>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const url = URL.createObjectURL(file);
    setImageUrl(url);
    setAdjustments({ offsetX: 0, offsetY: 0, scale: 1, rotation: 0 });
  };

  const startCamera = async () => {
    try {
      const s = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user" } });
      setStream(s);
      setCameraActive(true);
      if (videoRef.current) {
        videoRef.current.srcObject = s;
      }
    } catch (err) {
      console.error("Camera access denied:", err);
    }
  };

  const capturePhoto = () => {
    if (!videoRef.current || !canvasRef.current) return;
    const video = videoRef.current;
    const canvas = canvasRef.current;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    if (ctx) {
      ctx.drawImage(video, 0, 0);
      const url = canvas.toDataURL("image/png");
      setImageUrl(url);
      stopCamera();
    }
  };

  const stopCamera = () => {
    if (stream) {
      stream.getTracks().forEach(t => t.stop());
      setStream(null);
    }
    setCameraActive(false);
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    setIsDragging(true);
    setDragStart({ x: e.clientX, y: e.clientY });
  };

  const handleMouseMove = (e: React.MouseEvent) => {
    if (!isDragging) return;
    const dx = (e.clientX - dragStart.x) / 200;
    const dy = (e.clientY - dragStart.y) / 200;
    setAdjustments(prev => ({
      ...prev,
      offsetX: Math.max(-1, Math.min(1, prev.offsetX + dx)),
      offsetY: Math.max(-1, Math.min(1, prev.offsetY + dy)),
    }));
    setDragStart({ x: e.clientX, y: e.clientY });
  };

  const handleTouchStart = (e: React.TouchEvent) => {
    const t = e.touches[0];
    setIsDragging(true);
    setDragStart({ x: t.clientX, y: t.clientY });
  };

  const handleTouchMove = (e: React.TouchEvent) => {
    if (!isDragging) return;
    const t = e.touches[0];
    const dx = (t.clientX - dragStart.x) / 150;
    const dy = (t.clientY - dragStart.y) / 150;
    setAdjustments(prev => ({
      ...prev,
      offsetX: Math.max(-1, Math.min(1, prev.offsetX + dx)),
      offsetY: Math.max(-1, Math.min(1, prev.offsetY + dy)),
    }));
    setDragStart({ x: t.clientX, y: t.clientY });
  };

  const handleDragEnd = () => setIsDragging(false);

  const handleComplete = () => {
    if (imageUrl) {
      onComplete(imageUrl, adjustments);
    }
  };

  const resetAdjustments = () => {
    setAdjustments({ offsetX: 0, offsetY: 0, scale: 1, rotation: 0 });
  };

  return (
    <div className="absolute inset-0 bg-slate-950 z-50 flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-700">
        <h2 className="text-white text-lg font-semibold">Customize Avatar</h2>
        <button onClick={onCancel} className="w-8 h-8 flex items-center justify-center rounded-full hover:bg-slate-800">
          <X className="w-5 h-5 text-slate-400" />
        </button>
      </div>

      <div className="flex-1 flex flex-col items-center justify-center p-4 gap-4 overflow-y-auto">
        {!imageUrl && !cameraActive && (
          <div className="flex flex-col items-center gap-6 max-w-sm">
            <div className="w-48 h-48 rounded-full bg-slate-800 border-2 border-dashed border-slate-600 flex flex-col items-center justify-center gap-3">
              <Camera className="w-12 h-12 text-slate-600" />
              <p className="text-slate-500 text-sm text-center">Upload a photo<br />or use camera</p>
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => fileInputRef.current?.click()}
                className="flex items-center gap-2 px-5 py-3 bg-cyan-600 hover:bg-cyan-500 text-white rounded-xl font-medium transition-colors"
              >
                <Upload className="w-4 h-4" /> Upload
              </button>
              <button
                onClick={startCamera}
                className="flex items-center gap-2 px-5 py-3 bg-violet-600 hover:bg-violet-500 text-white rounded-xl font-medium transition-colors"
              >
                <Camera className="w-4 h-4" /> Camera
              </button>
            </div>
            <input
              ref={fileInputRef}
              type="file"
              accept="image/*"
              onChange={handleFileSelect}
              className="hidden"
            />
          </div>
        )}

        {cameraActive && (
          <div className="flex flex-col items-center gap-4">
            <div className="relative w-64 h-64 rounded-2xl overflow-hidden bg-black">
              <video ref={videoRef} autoPlay playsInline className="w-full h-full object-cover" />
            </div>
            <div className="flex gap-3">
              <button
                onClick={capturePhoto}
                className="px-6 py-3 bg-cyan-600 hover:bg-cyan-500 text-white rounded-xl font-medium"
              >
                Capture
              </button>
              <button
                onClick={stopCamera}
                className="px-6 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-xl font-medium"
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {imageUrl && (
          <div className="flex flex-col items-center gap-4 w-full max-w-md">
            {/* Preview area */}
            <div
              className="relative w-64 h-64 rounded-2xl overflow-hidden bg-slate-800 border border-slate-600 cursor-move touch-none"
              onMouseDown={handleMouseDown}
              onMouseMove={handleMouseMove}
              onMouseUp={handleDragEnd}
              onMouseLeave={handleDragEnd}
              onTouchStart={handleTouchStart}
              onTouchMove={handleTouchMove}
              onTouchEnd={handleDragEnd}
            >
              <img
                src={imageUrl}
                alt="Face preview"
                className="absolute max-w-none"
                style={{
                  left: `${50 + adjustments.offsetX * 50}%`,
                  top: `${50 + adjustments.offsetY * 50}%`,
                  transform: `translate(-50%, -50%) scale(${adjustments.scale}) rotate(${adjustments.rotation}deg)`,
                  width: "150%",
                  height: "auto",
                }}
                draggable={false}
              />
              {/* Face guide overlay */}
              <div className="absolute inset-0 pointer-events-none">
                <div className="absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 w-40 h-52 border-2 border-cyan-400/50 rounded-full" />
                <div className="absolute left-1/2 top-[35%] -translate-x-1/2 w-16 h-1 bg-cyan-400/30 rounded" />
                <div className="absolute left-1/2 top-[55%] -translate-x-1/2 w-10 h-0.5 bg-cyan-400/30 rounded" />
                <div className="absolute left-1/2 top-[70%] -translate-x-1/2 w-8 h-0.5 bg-cyan-400/30 rounded" />
              </div>
            </div>

            {/* Controls */}
            <div className="flex items-center gap-2">
              <button
                onClick={() => setAdjustments(p => ({ ...p, scale: Math.max(0.5, p.scale - 0.1) }))}
                className="w-10 h-10 bg-slate-800 border border-slate-600 rounded-full flex items-center justify-center text-white"
              >
                <ZoomOut className="w-4 h-4" />
              </button>
              <button
                onClick={() => setAdjustments(p => ({ ...p, scale: Math.min(2, p.scale + 0.1) }))}
                className="w-10 h-10 bg-slate-800 border border-slate-600 rounded-full flex items-center justify-center text-white"
              >
                <ZoomIn className="w-4 h-4" />
              </button>
              <button
                onClick={() => setAdjustments(p => ({ ...p, rotation: (p.rotation - 15) % 360 }))}
                className="w-10 h-10 bg-slate-800 border border-slate-600 rounded-full flex items-center justify-center text-white"
              >
                <RotateCw className="w-4 h-4 transform -scale-x-100" />
              </button>
              <button
                onClick={() => setAdjustments(p => ({ ...p, rotation: (p.rotation + 15) % 360 }))}
                className="w-10 h-10 bg-slate-800 border border-slate-600 rounded-full flex items-center justify-center text-white"
              >
                <RotateCw className="w-4 h-4" />
              </button>
              <button
                onClick={resetAdjustments}
                className="w-10 h-10 bg-slate-800 border border-slate-600 rounded-full flex items-center justify-center text-white"
              >
                <RefreshCw className="w-4 h-4" />
              </button>
            </div>

            <p className="text-slate-500 text-xs text-center">
              <Move className="w-3 h-3 inline mr-1" /> Drag to position face within guide
            </p>

            {/* Action buttons */}
            <div className="flex gap-3 w-full">
              <button
                onClick={() => { setImageUrl(null); stopCamera(); }}
                className="flex-1 py-3 bg-slate-700 hover:bg-slate-600 text-white rounded-xl font-medium"
              >
                Retake
              </button>
              <button
                onClick={handleComplete}
                className="flex-1 py-3 bg-cyan-600 hover:bg-cyan-500 text-white rounded-xl font-medium flex items-center justify-center gap-2"
              >
                <Check className="w-4 h-4" /> Apply
              </button>
            </div>
          </div>
        )}
      </div>

      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
}
