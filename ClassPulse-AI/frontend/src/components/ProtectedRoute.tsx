import {Navigate,Outlet} from 'react-router-dom';
import {useAuth} from '../auth/AuthProvider';
import {roleDashboardPath,type Role} from '../lib/api';
export default function ProtectedRoute({roles}:{roles:Role[]}){const {user,loading}=useAuth();if(loading)return <main className="center">Checking session…</main>;if(!user)return <Navigate to="/login" replace/>;if(!roles.includes(user.role))return <Navigate to={roleDashboardPath[user.role]} replace/>;return <Outlet/>}
