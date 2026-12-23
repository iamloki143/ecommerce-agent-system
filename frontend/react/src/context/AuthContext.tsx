import {createContext,useContext,useEffect,useState, type ReactNode} from 'react';import {api} from '../api';import type {User} from '../types';
type AuthValue={user:User|null;loading:boolean;login:(email:string,password:string)=>Promise<void>;register:(v:{username:string;email:string;phone_number:string;password:string})=>Promise<void>;logout:()=>Promise<void>;refreshUser:()=>Promise<void>};
const C=createContext<AuthValue|null>(null);
export function AuthProvider({children}:{children:ReactNode}){const [user,setUser]=useState<User|null>(null);const [loading,setLoading]=useState(true);
const refreshUser=async()=>{const {data}=await api.get<User>('/auth/me');setUser(data);};
useEffect(()=>{if(localStorage.getItem('techstore_access_token'))refreshUser().catch(()=>setUser(null)).finally(()=>setLoading(false));else setLoading(false);const handler=()=>setUser(null);window.addEventListener('techstore:unauthorized',handler);return()=>window.removeEventListener('techstore:unauthorized',handler);},[]);
const login=async(email:string,password:string)=>{const {data}=await api.post('/auth/login',{email,password});localStorage.setItem('techstore_access_token',data.access_token);localStorage.setItem('techstore_refresh_token',data.refresh_token);await refreshUser();};
const register=async(v:{username:string;email:string;phone_number:string;password:string})=>{await api.post('/auth/register',v);await login(v.email,v.password);};
const logout=async()=>{const token=localStorage.getItem('techstore_refresh_token');try{if(token)await api.post('/auth/logout',{refresh_token:token});}finally{localStorage.removeItem('techstore_access_token');localStorage.removeItem('techstore_refresh_token');setUser(null);}};
return <C.Provider value={{user,loading,login,register,logout,refreshUser}}>{children}</C.Provider>}
export const useAuth=()=>{const v=useContext(C);if(!v)throw new Error('useAuth must be used inside AuthProvider');return v;};
