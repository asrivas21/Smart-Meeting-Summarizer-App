import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { meetingsApi } from "../api/meetings";
import { Meeting } from "../types";

export default function Dashboard() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalMeetings: 0,
    totalTasks: 0,
    completedTasks: 0,
  });

  useEffect(() => {
    loadMeetings();
  }, []);

  const loadMeetings = async () => {
    try {
      const data = await meetingsApi.getMeetings();
      setMeetings(data);
      
      // Calculate stats
      let totalTasks = 0;
      let completedTasks = 0;
      
      for (const meeting of data) {
        if (meeting.status === "completed") {
          try {
            const detail = await meetingsApi.getMeeting(meeting.id);
            totalTasks += detail.tasks.length;
            completedTasks += detail.tasks.filter(t => t.status === "done").length;
          } catch (err) {
            console.error(`Failed to load meeting ${meeting.id}:`, err);
          }
        }
      }
      
      setStats({
        totalMeetings: data.length,
        totalTasks,
        completedTasks,
      });
    } catch (error) {
      console.error("Failed to load meetings:", error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "bg-green-100 text-green-800";
      case "processing":
        return "bg-blue-100 text-blue-800";
      case "queued":
        return "bg-yellow-100 text-yellow-800";
      case "failed":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-gray-500">Loading meetings...</div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Dashboard</h1>
        <p className="text-gray-600">View and manage your meeting summaries</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-sm font-medium text-gray-500">Total Meetings</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">
            {stats.totalMeetings}
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-sm font-medium text-gray-500">Total Tasks</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">
            {stats.totalTasks}
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-6">
          <div className="text-sm font-medium text-gray-500">Completed Tasks</div>
          <div className="mt-2 text-3xl font-bold text-gray-900">
            {stats.completedTasks}
          </div>
        </div>
      </div>

      {/* Meetings List */}
      <div className="bg-white rounded-lg shadow">
        <div className="px-6 py-4 border-b">
          <h2 className="text-xl font-semibold text-gray-900">Meetings</h2>
        </div>
        {meetings.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <p className="text-gray-500 mb-4">No meetings yet</p>
            <Link
              to="/meetings/new"
              className="inline-block px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
            >
              Create Your First Meeting
            </Link>
          </div>
        ) : (
          <div className="divide-y">
            {meetings.map((meeting) => (
              <Link
                key={meeting.id}
                to={`/meetings/${meeting.id}`}
                className="block px-6 py-4 hover:bg-gray-50 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1">
                    <h3 className="text-lg font-medium text-gray-900">
                      {meeting.title}
                    </h3>
                    <p className="text-sm text-gray-500 mt-1">
                      {new Date(meeting.created_at).toLocaleDateString()} at{" "}
                      {new Date(meeting.created_at).toLocaleTimeString()}
                    </p>
                    {meeting.participants && (
                      <p className="text-sm text-gray-500 mt-1">
                        Participants: {meeting.participants}
                      </p>
                    )}
                  </div>
                  <div className="flex items-center space-x-4">
                    <span
                      className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(
                        meeting.status
                      )}`}
                    >
                      {meeting.status}
                    </span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

