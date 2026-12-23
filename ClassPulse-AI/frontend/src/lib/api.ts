export type Role = 'admin' | 'teacher' | 'student';
export type User = {id:number;name:string;email:string;role:Role;department_id:number|null;department_name:string|null;institution_id:string|null;active:boolean;verified:boolean};
export const roleDashboardPath={admin:'/admin',teacher:'/teacher',student:'/student'};
const base=import.meta.env.VITE_API_BASE_URL || '/api';
export async function api<T=any>(path:string,options:RequestInit={}):Promise<T>{
 const res=await fetch(base+path,{...options,credentials:'include',headers:{'Content-Type':'application/json',...(options.headers||{})}});
 let data:any;try{data=await res.json()}catch{throw new Error('Server unavailable. Please retry.')}
 if(!res.ok){throw new Error(typeof data.detail==='string'?data.detail:res.status===401?'Please sign in.':'Please check your information.')}
 return data;
}
export const post=(body:any):RequestInit=>({method:'POST',body:JSON.stringify(body)});
