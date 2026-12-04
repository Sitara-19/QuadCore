
import { useEffect, useRef, useState } from 'react'
import {
  Mic,
  Square,
  Pause,
  Play,
  Trash2,
  AudioLines,
} from 'lucide-react'

export default function VoiceRecorder({ onRecordingComplete }) {
  const [status, setStatus] = useState('idle')
  const [audioUrl, setAudioUrl] = useState('')
  const [duration, setDuration] = useState(0)
  const [error, setError] = useState('')

  const mediaRecorderRef = useRef(null)
  const streamRef = useRef(null)
  const chunksRef = useRef([])
  const timerRef = useRef(null)
  const audioUrlRef = useRef('')

  const clearTimer = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current)
      timerRef.current = null
    }
  }

  const stopMicrophone = () => {
    streamRef.current?.getTracks().forEach((track) => track.stop())
    streamRef.current = null
  }

  const startTimer = () => {
    clearTimer()
    timerRef.current = setInterval(() => {
      setDuration((previous) => previous + 1)
    }, 1000)
  }

  const startRecording = async () => {
    try {
      setError('')
      setAudioUrl('')
      setDuration(0)
      chunksRef.current = []

      if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
        setError('Audio recording is not supported in this browser.')
        return
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      })

      streamRef.current = stream

      const mimeType = [
        'audio/webm;codecs=opus',
        'audio/webm',
        'audio/mp4',
      ].find((type) => MediaRecorder.isTypeSupported(type))

      const recorder = new MediaRecorder(
        stream,
        mimeType ? { mimeType } : undefined
      )

      mediaRecorderRef.current = recorder

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data)
        }
      }

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, {
          type: recorder.mimeType || 'audio/webm',
        })

        if (blob.size > 0) {
          const url = URL.createObjectURL(blob)

          if (audioUrlRef.current) {
            URL.revokeObjectURL(audioUrlRef.current)
          }

          audioUrlRef.current = url
          setAudioUrl(url)

          onRecordingComplete?.(blob)
        }

        stopMicrophone()
      }

      recorder.start()
      setStatus('recording')
      startTimer()
    } catch (err) {
      setStatus('idle')

      if (err.name === 'NotAllowedError') {
        setError('Microphone permission denied. Please allow microphone access.')
      } else if (err.name === 'NotFoundError') {
        setError('No microphone was found on this device.')
      } else {
        setError('Unable to start recording. Please try again.')
      }

      stopMicrophone()
    }
  }

  const pauseRecording = () => {
    if (mediaRecorderRef.current?.state === 'recording') {
      mediaRecorderRef.current.pause()
      clearTimer()
      setStatus('paused')
    }
  }

  const resumeRecording = () => {
    if (mediaRecorderRef.current?.state === 'paused') {
      mediaRecorderRef.current.resume()
      startTimer()
      setStatus('recording')
    }
  }

  const stopRecording = () => {
    const recorder = mediaRecorderRef.current

    if (recorder && recorder.state !== 'inactive') {
      recorder.stop()
    }

    clearTimer()
    setStatus('stopped')
  }

  const deleteRecording = () => {
    const recorder = mediaRecorderRef.current
    if (recorder && recorder.state !== 'inactive') {
      recorder.onstop = null
      recorder.stop()
    }

    clearTimer()
    stopMicrophone()

    if (audioUrlRef.current) {
      URL.revokeObjectURL(audioUrlRef.current)
      audioUrlRef.current = ''
    }

    chunksRef.current = []
    onRecordingComplete?.(null)
    setAudioUrl('')
    setDuration(0)
    setStatus('idle')
    setError('')
  }

  useEffect(() => {
    return () => {
      clearTimer()

      if (mediaRecorderRef.current?.state !== 'inactive') {
        mediaRecorderRef.current?.stop()
      }

      stopMicrophone()

      if (audioUrlRef.current) {
        URL.revokeObjectURL(audioUrlRef.current)
      }
    }
  }, [])

  const formatTime = (seconds) => {
    const minutes = Math.floor(seconds / 60)
    const remainingSeconds = seconds % 60

    return `${String(minutes).padStart(2, '0')}:${String(
      remainingSeconds
    ).padStart(2, '0')}`
  }

  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-xl bg-teal-100 p-3 text-teal-700">
          <Mic size={24} />
        </div>

        <div>
          <h2 className="text-lg font-bold text-slate-800">
            Voice Recording
          </h2>
          <p className="text-sm text-slate-500">
            Record the patient's conversation
          </p>
        </div>
      </div>

      <div className="rounded-xl bg-slate-50 p-6 text-center">
        <div className="mb-4 flex justify-center">
          <div className={`rounded-full p-5 ${
            status === 'recording'
              ? 'animate-pulse bg-red-100 text-red-600'
              : 'bg-teal-100 text-teal-700'
          }`}>
            <AudioLines size={38} />
          </div>
        </div>

        <p className="text-3xl font-bold tabular-nums text-slate-800">
          {formatTime(duration)}
        </p>

        <p className="mt-2 text-sm text-slate-500">
          {status === 'recording' && 'Recording in progress...'}
          {status === 'paused' && 'Recording paused'}
          {status === 'stopped' && 'Recording completed'}
          {status === 'idle' && 'Ready to record'}
        </p>

        <div className="mt-6 flex flex-wrap justify-center gap-3">
          {status === 'idle' && (
            <button
              type="button"
              onClick={startRecording}
              className="flex items-center gap-2 rounded-xl bg-teal-600 px-6 py-3 font-semibold text-white hover:bg-teal-700"
            >
              <Mic size={18} />
              Start Recording
            </button>
          )}

          {status === 'recording' && (
            <>
              <button
                type="button"
                onClick={pauseRecording}
                className="flex items-center gap-2 rounded-xl bg-yellow-500 px-5 py-3 font-semibold text-white hover:bg-yellow-600"
              >
                <Pause size={18} />
                Pause
              </button>

              <button
                type="button"
                onClick={stopRecording}
                className="flex items-center gap-2 rounded-xl bg-red-600 px-5 py-3 font-semibold text-white hover:bg-red-700"
              >
                <Square size={18} />
                Stop
              </button>
            </>
          )}

          {status === 'paused' && (
            <>
              <button
                type="button"
                onClick={resumeRecording}
                className="flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-3 font-semibold text-white hover:bg-teal-700"
              >
                <Play size={18} />
                Resume
              </button>

              <button
                type="button"
                onClick={stopRecording}
                className="flex items-center gap-2 rounded-xl bg-red-600 px-5 py-3 font-semibold text-white hover:bg-red-700"
              >
                <Square size={18} />
                Stop
              </button>
            </>
          )}
        </div>
      </div>

      {error && (
        <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      {audioUrl && (
        <div className="mt-5 space-y-3">
          <p className="text-sm font-semibold text-slate-700">
            Recorded Audio Preview
          </p>

          <audio controls src={audioUrl} className="w-full" />

          <button
            type="button"
            onClick={deleteRecording}
            className="flex items-center gap-2 rounded-lg border border-red-200 px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
          >
            <Trash2 size={16} />
            Delete Recording
          </button>
        </div>
      )}
    </section>
  )
}