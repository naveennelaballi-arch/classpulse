import {createContext,useContext,useState,useEffect, type ReactNode} from 'react';
import {api,type User} from '../lib/api';
type Auth={user:User|null;loading:boolean;authError:string|null;refreshUser:()=>Promise<void>;setUser:(u:User|null)=>void};
const Context=createContext<Auth|null>(null);
export function AuthProvider({children}:{children:ReactNode}){
 const [user,setUser]=useState<User|null>(null),[loading,setLoading]=useState(true),[authError,setAuthError]=useState<string|null>(null);
 async function refreshUser(){setLoading(true);try{setUser(await api('/auth/me'));setAuthError(null)}catch(e){setUser(null);const msg=(e as Error).message;setAuthError(msg==='Please sign in.'||msg.includes('Session expired')?null:msg)}finally{setLoading(false)}}
 useEffect(()=>{void refreshUser()},[]);
 return <Context.Provider value={{user,loading,authError,refreshUser,setUser}}>{children}</Context.Provider>
}
export function useAuth(){const x=useContext(Context);if(!x)throw Error('Missing auth provider');return x}
