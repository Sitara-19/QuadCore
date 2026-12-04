
import { useEffect, useRef, useState } from 'react'

export default function VoiceTranscription({ onTranscript }) {
  const [language, setLanguage] = useState('en-IN')
  const [listening, setListening] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [error, setError] = useState('')
  const recognitionRef = useRef(null)

  useEffect(() => {
    return () => {
      if (
        recognitionRef.current &&
        recognitionRef.current.state !== 'inactive'
      ) {
        recognitionRef.current.abort()
      }
      recognitionRef.current = null
    }
  }, [])

  const languages = [
    { code: 'en-IN', name: 'English (India)' },
    { code: 'kn-IN', name: 'ಕನ್ನಡ (Kannada)' },
    { code: 'hi-IN', name: 'हिन्दी (Hindi)' },
    { code: 'ta-IN', name: 'தமிழ் (Tamil)' },
    { code: 'te-IN', name: 'తెలుగు (Telugu)' },
    { code: 'ml-IN', name: 'മലയാളം (Malayalam)' },
  ]

  const startRecording = () => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition

    if (!SpeechRecognition) {
      setError('Speech recognition is not supported. Please use Chrome.')
      return
    }

    setTranscript('')
    setError('')

    const recognition = new SpeechRecognition()
    recognition.lang = language
    recognition.continuous = true
    recognition.interimResults = true

    recognition.onstart = () => setListening(true)

    recognition.onresult = (event) => {
      let text = ''

      for (let i = 0; i < event.results.length; i++) {
        text += event.results[i][0].transcript + ' '
      }

      const result = text.trim()
      setTranscript(result)
      onTranscript?.(result)
    }

    recognition.onerror = (event) => {
      const messages = {
        'not-allowed': 'Microphone permission denied. Please allow microphone access.',
        'no-speech': 'No speech was detected. Please try again.',
        'audio-capture': 'No microphone was found or it is unavailable.',
        'network': 'Speech recognition could not reach the network.',
      }
      setError(messages[event.error] || `Speech recognition error: ${event.error}`)
      setListening(false)
    }

    recognition.onend = () => setListening(false)

    recognitionRef.current = recognition
    recognition.start()
  }

  const stopRecording = () => {
    recognitionRef.current?.stop()
    setListening(false)
  }

  return (
    <div className="rounded-xl border bg-white p-5">
      <h2 className="mb-3 text-lg font-semibold">
        Voice Transcription
      </h2>

      <label className="mb-2 block font-medium">
        Select Language
      </label>

      <select
        value={language}
        onChange={(e) => setLanguage(e.target.value)}
        disabled={listening}
        className="mb-4 w-full rounded-lg border bg-white p-3"
      >
        {languages.map((item) => (
          <option key={item.code} value={item.code}>
            {item.name}
          </option>
        ))}
      </select>

      <div className="mb-4 flex gap-3">
        <button
          onClick={startRecording}
          disabled={listening}
          className="rounded-lg bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
        >
          Start Recording
        </button>

        <button
          onClick={stopRecording}
          disabled={!listening}
          className="rounded-lg bg-red-600 px-4 py-2 text-white disabled:opacity-50"
        >
          Stop Recording
        </button>
      </div>

      {listening && (
        <p className="mb-2 text-green-600">Listening...</p>
      )}

      <label className="mb-2 block font-medium">
        Transcribed Text
      </label>

      <textarea
        value={transcript}
        onChange={(e) => {
          setTranscript(e.target.value)
          onTranscript?.(e.target.value)
        }}
        placeholder="Your spoken words will appear here..."
        rows={5}
        className="w-full rounded-lg border border-slate-300 p-3"
      />

      {error && (
        <p className="mt-3 text-sm text-red-600">{error}</p>
      )}
    </div>
  )
}