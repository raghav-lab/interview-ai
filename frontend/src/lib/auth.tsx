import {createContext,useContext,useEffect,useState,ReactNode} from 'react'; import {api} from './api';
type User={id:number;name:string;email:string}; type Auth={user:User|null;loading:boolean;login:(email:string,password:string)=>Promise<void>;register:(name:string,email:string,password:string)=>Promise<void>;logout:()=>void};
const C=createContext<Auth>(null as any);
export function AuthProvider({children}:{children:ReactNode}){const [user,setUser]=useState<User|null>(()=>{try{return JSON.parse(localStorage.getItem('interviewai_user')||'null')}catch{return null}});const [loading,setLoading]=useState(true);
useEffect(()=>{const token=localStorage.getItem('interviewai_token');if(token)api.get('/api/auth/me').then(r=>{setUser(r.data);localStorage.setItem('interviewai_user',JSON.stringify(r.data))}).catch(()=>{localStorage.removeItem('interviewai_token');setUser(null)}).finally(()=>setLoading(false));else setLoading(false)},[]);
const save=(data:any)=>{localStorage.setItem('interviewai_token',data.access_token);localStorage.setItem('interviewai_user',JSON.stringify(data.user));setUser(data.user)};
const login=async(email:string,password:string)=>save((await api.post('/api/auth/login',{email,password})).data);
const register=async(name:string,email:string,password:string)=>save((await api.post('/api/auth/register',{name,email,password})).data);
const logout=()=>{localStorage.removeItem('interviewai_token');localStorage.removeItem('interviewai_user');setUser(null)};
return <C.Provider value={{user,loading,login,register,logout}}>{children}</C.Provider>}
export const useAuth=()=>useContext(C);
