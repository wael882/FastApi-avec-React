import "./css/App.css";
import { Routes, Route } from "react-router-dom";
import DashboardLayout from "./dashboard/DashboardLayout";
import Dashboard from "./dashboard/Dashboard.tsx";
import Profil from "./dashboard/Profil.tsx";
import Login from "./auth/Login.tsx";
import Register from "./auth/Register.tsx";

function App() {
  return (
    <>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard" element={<DashboardLayout />}>
          <Route index element={<Dashboard />} />
          <Route path="/dashboard/profil" element={<Profil />} />
        </Route>
      </Routes>
    </>
  );
}

export default App;
