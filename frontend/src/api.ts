const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api/v1";
export async function login(email: string, password: string) {
 const response = await fetch(`${API_URL}/auth/login`, {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({username:email,password})});
 if(!response.ok) throw new Error(response.status===401 ? "بيانات الدخول غير صحيحة" : "تعذر الاتصال بالخادم");
 return response.json();
}
export async function getProfile(token:string) {
 const response=await fetch(`${API_URL}/auth/me`,{headers:{Authorization:`Bearer ${token}`}});
 if(!response.ok) throw new Error("انتهت جلسة الدخول");
 return response.json();
}
