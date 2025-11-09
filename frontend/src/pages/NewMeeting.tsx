import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { meetingsApi } from "../api/meetings";

export default function NewMeeting() {
  const navigate = useNavigate();
  const [title, setTitle] = useState("");
  const [participants, setParticipants] = useState("");
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);
  const [meetingId, setMeetingId] = useState<number | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      // Validate file type
      const allowedTypes = ["audio/mpeg", "audio/wav", "audio/mp4", "audio/x-m4a"];
      if (!allowedTypes.some(type => file.type.includes(type.split("/")[1]))) {
        setError("Invalid file type. Please upload MP3, WAV, or M4A files.");
        return;
      }
      // Validate file size (60 minutes at ~1MB per minute = ~60MB)
      if (file.size > 60 * 1024 * 1024) {
        setError("File size too large. Maximum 60MB.");
        return;
      }
      setAudioFile(file);
      setError(null);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!title || !audioFile) {
      setError("Please provide a title and audio file.");
      return;
    }

    setUploading(true);
    setError(null);

    try {
      const meeting = await meetingsApi.createMeeting(
        title,
        participants || null,
        audioFile
      );
      
      setMeetingId(meeting.id);
      setUploading(false);
      setProcessing(true);

      // Poll for completion
      const pollInterval = setInterval(async () => {
        try {
          const updated = await meetingsApi.getMeeting(meeting.id);
          if (updated.status === "completed") {
            clearInterval(pollInterval);
            navigate(`/meetings/${meeting.id}`);
          } else if (updated.status === "failed") {
            clearInterval(pollInterval);
            setError("Processing failed. Please try again.");
            setProcessing(false);
          }
        } catch (err) {
          console.error("Polling error:", err);
        }
      }, 3000); // Poll every 3 seconds

      // Timeout after 10 minutes
      setTimeout(() => {
        clearInterval(pollInterval);
        if (processing) {
          setError("Processing is taking longer than expected. You can check back later.");
          setProcessing(false);
        }
      }, 10 * 60 * 1000);

    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to upload meeting. Please try again.");
      setUploading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">New Meeting</h1>

      {processing ? (
        <div className="bg-white rounded-lg shadow p-8 text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Processing Meeting
          </h2>
          <p className="text-gray-600">
            Your meeting is being transcribed and analyzed. This may take a few minutes...
          </p>
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="bg-white rounded-lg shadow p-6">
          <div className="space-y-6">
            <div>
              <label
                htmlFor="title"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Meeting Title *
              </label>
              <input
                type="text"
                id="title"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>

            <div>
              <label
                htmlFor="participants"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Participants (optional)
              </label>
              <input
                type="text"
                id="participants"
                value={participants}
                onChange={(e) => setParticipants(e.target.value)}
                placeholder="e.g., John Doe, Jane Smith"
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div>
              <label
                htmlFor="audio"
                className="block text-sm font-medium text-gray-700 mb-2"
              >
                Audio File * (MP3, WAV, or M4A, max 60MB)
              </label>
              <input
                type="file"
                id="audio"
                accept="audio/mpeg,audio/wav,audio/mp4,audio/x-m4a"
                onChange={handleFileChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
              {audioFile && (
                <p className="mt-2 text-sm text-gray-500">
                  Selected: {audioFile.name} ({(audioFile.size / 1024 / 1024).toFixed(2)} MB)
                </p>
              )}
            </div>

            {error && (
              <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
                {error}
              </div>
            )}

            <div className="flex space-x-4">
              <button
                type="submit"
                disabled={uploading || !title || !audioFile}
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {uploading ? "Uploading..." : "Upload Meeting"}
              </button>
              <button
                type="button"
                onClick={() => navigate("/")}
                className="px-6 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 transition-colors"
              >
                Cancel
              </button>
            </div>
          </div>
        </form>
      )}
    </div>
  );
}

