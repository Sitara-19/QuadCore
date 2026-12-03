
import { useEffect, useRef, useState } from 'react'
import {
  Camera,
  CameraOff,
  RefreshCw,
  RotateCcw,
  Trash2,
  CheckCircle,
} from 'lucide-react'

export default function CameraCapture({ onImageCapture }) {
  const videoRef = useRef(null)
  const streamRef = useRef(null)
  const imageUrlRef = useRef('')

  const [cameraActive, setCameraActive] = useState(false)
  const [facingMode, setFacingMode] = useState('environment')
  const [capturedImage, setCapturedImage] = useState('')
  const [error, setError] = useState('')

  const stopCamera = () => {
    streamRef.current?.getTracks().forEach((track) => track.stop())
    streamRef.current = null

    if (videoRef.current) {
      videoRef.current.srcObject = null
    }

    setCameraActive(false)
  }

  const startCamera = async (mode = facingMode) => {
    try {
      setError('')

      if (!navigator.mediaDevices?.getUserMedia) {
        setError('Camera access is not supported in this browser.')
        return
      }

      stopCamera()

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: mode },
          width: { ideal: 1920 },
          height: { ideal: 1080 },
        },
        audio: false,
      })

      streamRef.current = stream

      if (videoRef.current) {
        videoRef.current.srcObject = stream
        await videoRef.current.play()
      }

      setCameraActive(true)
    } catch (err) {
      setCameraActive(false)

      if (err.name === 'NotAllowedError') {
        setError('Camera permission denied. Please allow camera access.')
      } else if (err.name === 'NotFoundError') {
        setError('No camera was found on this device.')
      } else {
        setError('Unable to access the camera. Please try again.')
      }

      stopCamera()
    }
  }

  const switchCamera = async () => {
    const nextMode =
      facingMode === 'environment' ? 'user' : 'environment'

    setFacingMode(nextMode)
    await startCamera(nextMode)
  }

  const captureImage = () => {
    const video = videoRef.current

    if (!video || !video.videoWidth || !video.videoHeight) {
      setError('Camera is not ready. Please wait and try again.')
      return
    }

    const canvas = document.createElement('canvas')
    canvas.width = video.videoWidth
    canvas.height = video.videoHeight

    const context = canvas.getContext('2d')

    if (!context) {
      setError('Unable to capture image.')
      return
    }

    context.drawImage(video, 0, 0, canvas.width, canvas.height)

    canvas.toBlob((blob) => {
      if (!blob) {
        setError('Image capture failed. Please try again.')
        return
      }

      if (imageUrlRef.current) {
        URL.revokeObjectURL(imageUrlRef.current)
      }

      const url = URL.createObjectURL(blob)

      imageUrlRef.current = url
      setCapturedImage(url)
      setError('')
      onImageCapture?.(blob)

      stopCamera()
    }, 'image/jpeg', 0.9)
  }

  const retakeImage = async () => {
    if (imageUrlRef.current) {
      URL.revokeObjectURL(imageUrlRef.current)
      imageUrlRef.current = ''
    }

    setCapturedImage('')
    onImageCapture?.(null)

    await startCamera()
  }

  const deleteImage = () => {
    if (imageUrlRef.current) {
      URL.revokeObjectURL(imageUrlRef.current)
      imageUrlRef.current = ''
    }

    setCapturedImage('')
    onImageCapture?.(null)
  }

  useEffect(() => {
    return () => {
      streamRef.current?.getTracks().forEach((track) => track.stop())

      if (imageUrlRef.current) {
        URL.revokeObjectURL(imageUrlRef.current)
      }
    }
  }, [])

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-xl bg-blue-100 p-3 text-blue-700">
          <Camera size={24} />
        </div>

        <div>
          <h2 className="text-lg font-bold text-slate-800">
            Camera Capture
          </h2>
          <p className="text-sm text-slate-500">
            Capture prescriptions and medical documents
          </p>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl bg-slate-950">
        {capturedImage ? (
          <img
            src={capturedImage}
            alt="Captured medical document"
            className="max-h-[450px] w-full object-contain"
          />
        ) : (
          <div className="relative">
            <video
              ref={videoRef}
              autoPlay
              muted
              playsInline
              className={`max-h-[450px] min-h-[240px] w-full object-contain ${
                cameraActive ? '' : 'hidden'
              }`}
            />

            {!cameraActive && (
              <div className="flex min-h-[240px] flex-col items-center justify-center gap-3 text-slate-400">
                <CameraOff size={42} />
                <p className="text-sm">Camera preview will appear here</p>
              </div>
            )}
          </div>
        )}
      </div>

      {error && (
        <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      <div className="mt-5 flex flex-wrap gap-3">
        {!cameraActive && !capturedImage && (
          <button
            type="button"
            onClick={() => startCamera()}
            className="flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white hover:bg-teal-700"
          >
            <Camera size={18} />
            Open Camera
          </button>
        )}

        {cameraActive && (
          <>
            <button
              type="button"
              onClick={captureImage}
              className="flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white hover:bg-teal-700"
            >
              <Camera size={18} />
              Capture Image
            </button>

            <button
              type="button"
              onClick={switchCamera}
              className="flex items-center gap-2 rounded-xl border border-slate-200 px-4 py-3 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              <RefreshCw size={17} />
              Switch Camera
            </button>

            <button
              type="button"
              onClick={stopCamera}
              className="flex items-center gap-2 rounded-xl border border-red-200 px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50"
            >
              <CameraOff size={17} />
              Close Camera
            </button>
          </>
        )}

        {capturedImage && (
          <>
            <button
              type="button"
              onClick={retakeImage}
              className="flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white hover:bg-teal-700"
            >
              <RotateCcw size={18} />
              Retake
            </button>

            <button
              type="button"
              onClick={deleteImage}
              className="flex items-center gap-2 rounded-xl border border-red-200 px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50"
            >
              <Trash2 size={17} />
              Delete
            </button>

            <span className="flex items-center gap-2 rounded-xl bg-green-50 px-4 py-3 text-sm font-medium text-green-700">
              <CheckCircle size={17} />
              Image captured
            </span>
          </>
        )}
      </div>
    </section>
  )
}