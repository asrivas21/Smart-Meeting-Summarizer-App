import { Routes, Route } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import MeetingDetail from "./pages/MeetingDetail";
import NewMeeting from "./pages/NewMeeting";
import Layout from "./components/Layout";

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/meetings/new" element={<NewMeeting />} />
        <Route path="/meetings/:id" element={<MeetingDetail />} />
      </Routes>
    </Layout>
  );
}

export default App;
