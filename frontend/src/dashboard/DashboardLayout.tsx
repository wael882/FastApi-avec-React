import Navbar from "../componants/navbar";
import { Outlet } from "react-router-dom";

function DashboardLayout() {
  return (
    <>
      <header>
        <Navbar />
      </header>
      <main>
        <Outlet />
      </main>
    </>
  );
}

export default DashboardLayout;
