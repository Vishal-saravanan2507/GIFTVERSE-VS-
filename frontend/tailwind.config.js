/** @type {import('tailwindcss').Config} */
export default {
  content:["./index.html","./src/**/*.{js,ts,jsx,tsx}"],
  theme:{extend:{
    colors:{forest:"#2f4a36",cream:"#f7f3e8",sage:"#829579",clay:"#a66d4a",gold:"#c79a50",ink:"#263229"},
    fontFamily:{serif:["Georgia","serif"],sans:["Inter","Segoe UI","sans-serif"]},
    borderRadius:{gift:"18px","gift-lg":"28px"}
  }}
}
