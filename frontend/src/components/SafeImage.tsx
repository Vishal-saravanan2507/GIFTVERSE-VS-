import { useState } from "react";
import { API } from "../api";

export function SafeImage({src,alt,className="",category="gift",lightbox=true}:{
  src?:string;alt:string;className?:string;category?:string;lightbox?:boolean
}) {
  const [failed,setFailed]=useState(false);
  const [loaded,setLoaded]=useState(false);
  const [open,setOpen]=useState(false);
  const resolved = !src ? "" : src.startsWith("http") || src.startsWith("data:")
    ? src : `${API}${src}`;
  const fallback = `${API}/static/images/products/category-${category}.svg`;
  const shown = failed ? fallback : resolved;
  return <>
    <div className={`safe-image ${className}`}>
      {!loaded && <div className="image-skeleton" aria-hidden="true"/>}
      <img src={shown} alt={alt} loading="lazy"
        onLoad={()=>setLoaded(true)}
        onError={()=>{if(!failed){setFailed(true);setLoaded(true)} else setLoaded(true)}}
        onClick={()=>lightbox&&setOpen(true)}
        className={loaded?"loaded":""}/>
    </div>
    {open&&<div className="lightbox" role="dialog" aria-modal="true" aria-label={`Enlarged image: ${alt}`} onClick={()=>setOpen(false)}>
      <button aria-label="Close enlarged image" onClick={()=>setOpen(false)}>×</button>
      <img src={shown} alt={alt}/>
    </div>}
  </>
}
