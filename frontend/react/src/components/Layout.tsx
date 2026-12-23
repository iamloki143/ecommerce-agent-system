import {NavLink,Outlet,useNavigate} from 'react-router-dom';
import {useState} from 'react';
import {useAuth} from '../context/AuthContext';
import {ShoppingBag,Search,ShoppingCart,UserRound,Package,MessageCircle,LayoutDashboard,Boxes,Tags,Activity,LogOut,Truck,ChevronDown,Menu,X} from 'lucide-react';
export default function Layout(){
 const {user,logout}=useAuth(); const nav=useNavigate(); const [profileOpen,setProfileOpen]=useState(false); const [mobileOpen,setMobileOpen]=useState(false);
 const staff=[['Inventory','/admin/inventory',Boxes],['Categories','/admin/categories',Tags],['Products','/admin/products',Package],['Shipments','/admin/shipments',Truck],['Agent logs','/admin/agent-logs',Activity]] as const;
 return <div className="store-shell">
  <header className="store-header">
   <button className="mobile-menu" onClick={()=>setMobileOpen(!mobileOpen)} aria-label="Toggle menu">{mobileOpen?<X/>:<Menu/>}</button>
   <NavLink to="/dashboard" className="store-brand"><span className="store-brand-icon"><ShoppingBag size={21}/></span><span>tech<span>store</span></span></NavLink>
   <form className="header-search" onSubmit={e=>{e.preventDefault();const q=(new FormData(e.currentTarget).get('q')||'').toString();nav(`/products?q=${encodeURIComponent(q)}`);}}><input name="q" placeholder="Search TechStore products..." /><button aria-label="Search"><Search size={19}/></button></form>
   <nav className="header-actions">
    <NavLink to="/orders" className="header-link"><Package size={19}/><span><small>Returns</small><b>& Orders</b></span></NavLink>
    <NavLink to="/cart" className="header-link cart-header"><ShoppingCart size={22}/><b>Cart</b></NavLink>
    <div className="profile-wrap"><button className="profile-trigger" onClick={()=>setProfileOpen(!profileOpen)}><span className="profile-avatar">{user?.username?.[0]?.toUpperCase()||'U'}</span><span className="profile-label"><small>Hello, {user?.username||'there'}</small><b>Account <ChevronDown size={13}/></b></span></button>
     {profileOpen&&<div className="profile-menu"><div className="profile-menu-user"><b>{user?.username}</b><small>{user?.email}</small><em>{user?.role}</em></div><NavLink to="/profile" onClick={()=>setProfileOpen(false)}>My profile</NavLink><NavLink to="/orders" onClick={()=>setProfileOpen(false)}>My orders</NavLink><NavLink to="/payments" onClick={()=>setProfileOpen(false)}>Payments</NavLink><NavLink to="/shipments" onClick={()=>setProfileOpen(false)}>Delivery tracking</NavLink><NavLink to="/support" onClick={()=>setProfileOpen(false)}>AI customer support</NavLink><button onClick={async()=>{await logout();nav('/login');}}> <LogOut size={15}/> Sign out</button></div>}
    </div>
   </nav>
  </header>
  <div className="store-subnav"><NavLink to="/dashboard"><LayoutDashboard size={15}/> Home</NavLink><NavLink to="/products"><Package size={15}/> All products</NavLink><NavLink to="/orders"><Package size={15}/> Your orders</NavLink><NavLink to="/support"><MessageCircle size={15}/> AI support</NavLink>{user?.role!=='customer'&&<div className="ops-menu"><span>Operations ▾</span><div>{staff.filter(([label])=>user?.role==='admin'||label==='Shipments'||label==='Agent logs').map(([label,to,Icon])=><NavLink key={to} to={to}><Icon size={15}/>{label}</NavLink>)}</div></div>}<span className="subnav-spacer"/><span className="role-chip">{user?.role?.toUpperCase()} ACCOUNT</span></div>
  {mobileOpen&&<div className="mobile-drawer"><NavLink to="/dashboard" onClick={()=>setMobileOpen(false)}>Home</NavLink><NavLink to="/products" onClick={()=>setMobileOpen(false)}>All products</NavLink><NavLink to="/orders" onClick={()=>setMobileOpen(false)}>Your orders</NavLink><NavLink to="/cart" onClick={()=>setMobileOpen(false)}>Cart</NavLink><NavLink to="/profile" onClick={()=>setMobileOpen(false)}>My profile</NavLink></div>}
  <main className="store-main"><Outlet/></main>
  <footer className="store-footer"><b>techstore</b><span>Smart shopping. Helpful support. Powered by TechStore AI.</span><span>© {new Date().getFullYear()} TechStore</span></footer>
 </div>
}
