import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { meetingsApi } from "../api/meetings";
import { tasksApi } from "../api/tasks";
import type { MeetingDetail as MeetingDetailType, Task, TaskUpdate } from "../types";

export default function MeetingDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [meeting, setMeeting] = useState<MeetingDetailType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [editingTask, setEditingTask] = useState<number | null>(null);
  const [transcript, setTranscript] = useState<string | null>(null);
  const [showTranscript, setShowTranscript] = useState(false);

  useEffect(() => {
    if (id) {
      loadMeeting();
    }
  }, [id]);

  const loadMeeting = async () => {
    try {
      const data = await meetingsApi.getMeeting(Number(id));
      setMeeting(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load meeting");
    } finally {
      setLoading(false);
    }
  };

  const handleTaskUpdate = async (taskId: number, update: TaskUpdate) => {
    try {
      const updated = await tasksApi.updateTask(taskId, update);
      if (meeting) {
        setMeeting({
          ...meeting,
          tasks: meeting.tasks.map((t) => (t.id === taskId ? updated : t)),
        });
      }
      setEditingTask(null);
    } catch (err) {
      console.error("Failed to update task:", err);
      alert("Failed to update task. Please try again.");
    }
  };

  const handleCopySummary = () => {
    if (!meeting) return;

    const lines: string[] = [];
    lines.push(`Meeting: ${meeting.title}`);
    lines.push(`Date: ${new Date(meeting.created_at).toLocaleDateString()}`);
    lines.push("");

    if (meeting.summary && meeting.summary.length > 0) {
      lines.push("SUMMARY:");
      meeting.summary.forEach((bullet) => lines.push(`• ${bullet}`));
      lines.push("");
    }

    if (meeting.decisions && meeting.decisions.length > 0) {
      lines.push("DECISIONS:");
      meeting.decisions.forEach((decision) => lines.push(`• ${decision}`));
      lines.push("");
    }

    navigator.clipboard.writeText(lines.join("\n"));
    alert("Summary copied to clipboard!");
  };

  const handleExportEmail = async () => {
    if (!id) return;

    try {
      const exportData = await meetingsApi.getEmailExport(Number(id));
      const mailtoLink = `mailto:?subject=${encodeURIComponent(
        exportData.subject
      )}&body=${encodeURIComponent(exportData.body)}`;
      window.location.href = mailtoLink;
    } catch (err) {
      console.error("Failed to export email:", err);
      alert("Failed to export email. Please try again.");
    }
  };

  const handleExportCSV = async () => {
    if (!id) return;

    try {
      await meetingsApi.downloadCSV(Number(id));
    } catch (err) {
      console.error("Failed to export CSV:", err);
      alert("Failed to export CSV. Please try again.");
    }
  };

  const loadTranscript = async () => {
    if (!id || transcript) return;

    try {
      const data = await meetingsApi.getTranscript(Number(id));
      setTranscript(data.text);
    } catch (err) {
      console.error("Failed to load transcript:", err);
      setTranscript("Transcript not available.");
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-gray-500">Loading meeting...</div>
      </div>
    );
  }

  if (error || !meeting) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
        {error || "Meeting not found"}
      </div>
    );
  }

  const getStatusColor = (status: string) => {
    return status === "done"
      ? "bg-green-100 text-green-800"
      : "bg-yellow-100 text-yellow-800";
  };

  return (
    <div>
      <div className="mb-6">
        <button
          onClick={() => navigate("/")}
          className="text-blue-600 hover:text-blue-800 mb-4"
        >
          ← Back to Dashboard
        </button>
        <h1 className="text-3xl font-bold text-gray-900">{meeting.title}</h1>
        <p className="text-gray-600 mt-2">
          {new Date(meeting.created_at).toLocaleDateString()} at{" "}
          {new Date(meeting.created_at).toLocaleTimeString()}
        </p>
        {meeting.participants && (
          <p className="text-gray-600 mt-1">Participants: {meeting.participants}</p>
        )}
      </div>

      {meeting.status === "processing" && (
        <div className="bg-blue-50 border border-blue-200 text-blue-700 px-4 py-3 rounded mb-6">
          <div className="flex items-center">
            <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600 mr-3"></div>
            Processing meeting... This may take a few minutes.
          </div>
        </div>
      )}

      {meeting.status === "completed" && (
        <>
          {/* Action Buttons */}
          <div className="flex space-x-4 mb-6">
            <button
              onClick={handleCopySummary}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 transition-colors"
            >
              Copy Summary
            </button>
            <button
              onClick={handleExportEmail}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 transition-colors"
            >
              Export Email
            </button>
            <button
              onClick={handleExportCSV}
              className="px-4 py-2 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300 transition-colors"
            >
              Export CSV
            </button>
          </div>

          {/* Summary Section */}
          {meeting.summary && meeting.summary.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Summary</h2>
              <ul className="list-disc list-inside space-y-2">
                {meeting.summary.map((bullet, idx) => (
                  <li key={idx} className="text-gray-700">
                    {bullet}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Decisions Section */}
          {meeting.decisions && meeting.decisions.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6 mb-6">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Decisions</h2>
              <ul className="list-disc list-inside space-y-2">
                {meeting.decisions.map((decision, idx) => (
                  <li key={idx} className="text-gray-700">
                    {decision}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Action Items Section */}
          <div className="bg-white rounded-lg shadow p-6 mb-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Action Items</h2>
            {meeting.tasks.length === 0 ? (
              <p className="text-gray-500">No action items found.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Task
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Owner
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Due Date
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Status
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {meeting.tasks.map((task) => (
                      <tr key={task.id} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          {editingTask === task.id ? (
                            <input
                              type="text"
                              defaultValue={task.text}
                              onBlur={(e) => {
                                if (e.target.value !== task.text) {
                                  handleTaskUpdate(task.id, { text: e.target.value });
                                } else {
                                  setEditingTask(null);
                                }
                              }}
                              onKeyDown={(e) => {
                                if (e.key === "Enter") {
                                  e.currentTarget.blur();
                                } else if (e.key === "Escape") {
                                  setEditingTask(null);
                                }
                              }}
                              className="w-full px-2 py-1 border border-gray-300 rounded"
                              autoFocus
                            />
                          ) : (
                            <span
                              onClick={() => setEditingTask(task.id)}
                              className="cursor-pointer hover:text-blue-600"
                            >
                              {task.text}
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          {editingTask === task.id ? (
                            <input
                              type="text"
                              defaultValue={task.owner || ""}
                              placeholder="Owner name"
                              onBlur={(e) => {
                                handleTaskUpdate(task.id, {
                                  owner: e.target.value || null,
                                });
                              }}
                              onKeyDown={(e) => {
                                if (e.key === "Enter") {
                                  e.currentTarget.blur();
                                } else if (e.key === "Escape") {
                                  setEditingTask(null);
                                }
                              }}
                              className="w-full px-2 py-1 border border-gray-300 rounded"
                            />
                          ) : (
                            <span
                              onClick={() => setEditingTask(task.id)}
                              className="cursor-pointer hover:text-blue-600"
                            >
                              {task.owner || "—"}
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          {editingTask === task.id ? (
                            <input
                              type="date"
                              defaultValue={
                                task.due_date
                                  ? new Date(task.due_date).toISOString().split("T")[0]
                                  : ""
                              }
                              onBlur={(e) => {
                                handleTaskUpdate(task.id, {
                                  due_date: e.target.value || null,
                                });
                              }}
                              onKeyDown={(e) => {
                                if (e.key === "Escape") {
                                  setEditingTask(null);
                                }
                              }}
                              className="w-full px-2 py-1 border border-gray-300 rounded"
                            />
                          ) : (
                            <span
                              onClick={() => setEditingTask(task.id)}
                              className="cursor-pointer hover:text-blue-600"
                            >
                              {task.due_date
                                ? new Date(task.due_date).toLocaleDateString()
                                : "—"}
                            </span>
                          )}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <button
                            onClick={() => {
                              handleTaskUpdate(task.id, {
                                status: task.status === "open" ? "done" : "open",
                              });
                            }}
                            className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(
                              task.status
                            )} hover:opacity-80 transition-opacity`}
                          >
                            {task.status}
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>

          {/* Transcript Section */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-semibold text-gray-900">Transcript</h2>
              <button
                onClick={() => {
                  if (!showTranscript) {
                    loadTranscript();
                  }
                  setShowTranscript(!showTranscript);
                }}
                className="text-blue-600 hover:text-blue-800"
              >
                {showTranscript ? "Hide" : "Show"} Transcript
              </button>
            </div>
            {showTranscript && (
              <div className="mt-4">
                {transcript ? (
                  <div className="bg-gray-50 rounded p-4 max-h-96 overflow-y-auto">
                    <p className="text-gray-700 whitespace-pre-wrap">{transcript}</p>
                  </div>
                ) : (
                  <p className="text-gray-500">Transcript not available.</p>
                )}
              </div>
            )}
          </div>
        </>
      )}

      {meeting.status === "failed" && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          Meeting processing failed. Please try uploading again.
        </div>
      )}
    </div>
  );
}

