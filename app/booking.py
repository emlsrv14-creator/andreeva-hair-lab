<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="theme-color" content="#180e28">
<title>ANDREEVA HAIR LAB — Колесо удачи</title>
<script src="https://telegram.org/js/telegram-web-app.js"></script>
<style>
*{box-sizing:border-box}
html,body{width:100%;height:100%;margin:0}


body{
 background:
   radial-gradient(ellipse at 50% 42%,rgba(145,20,220,.30) 0%,transparent 48%),
   radial-gradient(ellipse at 0% 12%,rgba(255,35,180,.20),transparent 42%),
   radial-gradient(ellipse at 100% 85%,rgba(20,100,255,.22),transparent 42%),
   radial-gradient(ellipse at 50% 100%,rgba(100,20,180,.18),transparent 45%),
   linear-gradient(145deg,#05020c 0%,#10051e 48%,#030612 100%);
 color:#fff5ff;
 font-family:Arial,sans-serif;
 text-align:center;
 overflow:hidden;
 position:relative;
 padding:env(safe-area-inset-top) 12px env(safe-area-inset-bottom);
}


body:before{
 content:"";
 position:fixed;
 inset:0;
 pointer-events:none;
 z-index:0;
 background-image:
 radial-gradient(2px 2px at 20px 30px,#fff 98%,transparent),
 radial-gradient(2px 2px at 80px 120px,#d9a8ff 98%,transparent),
 radial-gradient(3px 3px at 150px 70px,#fff 98%,transparent),
 radial-gradient(2px 2px at 220px 170px,#b65cff 98%,transparent);
 background-size:250px 210px;
 opacity:.3;
 animation:snowfall 14s linear infinite;
}

@keyframes snowfall{
 from{background-position:0 -210px}
 to{background-position:80px 420px}
}
.christmas-overlay{
  position:fixed;
  inset:0;
  pointer-events:none;
  overflow:hidden;
  z-index:0;
}

.christmas-item{
  position:absolute;
  display:block;
  opacity:.75;
  filter:
    drop-shadow(0 0 5px rgba(255,90,210,.65))
    drop-shadow(0 0 9px rgba(145,90,255,.4))
    drop-shadow(0 0 12px rgba(70,170,255,.25));
  animation:christmasFloat 14s ease-in-out infinite alternate;
}

.tree-a{top:12%;left:3%;font-size:25px}
.star-a{top:22%;right:6%;font-size:20px;animation-delay:.5s}
.candy-a{top:43%;left:2%;font-size:21px;animation-delay:1s}
.snow-a{top:62%;right:3%;font-size:19px;animation-delay:1.5s}
.tree-b{bottom:13%;right:5%;font-size:24px;animation-delay:2s}
.star-b{bottom:30%;left:5%;font-size:22px;animation-delay:.8s}
.candy-b{top:72%;left:3%;font-size:22px;animation-delay:1.8s}
.bow-a{top:35%;right:3%;font-size:22px;animation-delay:1.2s}
.star-c{top:8%;right:28%;font-size:19px;animation-delay:2.2s}
.snow-b{bottom:8%;left:30%;font-size:18px;animation-delay:1.4s}
.gift-a{top:16%;left:18%;font-size:20px;animation-delay:.7s}
.bell-a{top:29%;left:4%;font-size:19px;animation-delay:1.6s}
.ball-a{top:52%;right:7%;font-size:20px;animation-delay:2.3s}
.candy-c{top:81%;right:18%;font-size:21px;animation-delay:1.1s}
.snow-c{top:7%;left:42%;font-size:17px;animation-delay:2.6s}
.star-d{top:54%;left:10%;font-size:18px;animation-delay:1.9s}
.gift-b{bottom:19%;left:23%;font-size:20px;animation-delay:.4s}
.snow-d{top:76%;right:28%;font-size:19px;animation-delay:2.1s}
@keyframes christmasFloat{
  from{
    transform:translateY(-4px) rotate(-5deg) scale(.96);
    opacity:.55;
    filter:
      drop-shadow(0 0 4px rgba(255,90,210,.45))
      drop-shadow(0 0 7px rgba(145,90,255,.3));
  }
  50%{
    opacity:.9;
    filter:
      drop-shadow(0 0 8px rgba(255,90,210,.7))
      drop-shadow(0 0 13px rgba(145,90,255,.55));
  }
  to{
    transform:translateY(5px) rotate(5deg) scale(1.04);
    opacity:.7;
    filter:
      drop-shadow(0 0 7px rgba(70,170,255,.6))
      drop-shadow(0 0 12px rgba(255,90,210,.45));
  }
}
.page{
 position:relative;
 z-index:1;
 width:100%;
 max-width:520px;
 height:100dvh;
 max-height:100dvh;
 box-sizing:border-box;
 margin:0 auto;
 display:flex;
 flex-direction:column;
 align-items:center;
 justify-content:flex-start;
 gap:2px;
 padding:2px 0 calc(72px + env(safe-area-inset-bottom));
 overflow:hidden;
}


h1{
 font-size:clamp(17px,4.8vw,23px);
 letter-spacing:1.5px;
 margin:2px 0;
 color:#fff0ff;
 text-shadow:
  0 0 5px #ff8be5,
  0 0 14px #ff38bd,
  0 0 27px #a52bff,
  0 0 38px rgba(36,140,255,.55);
 flex-shrink:0;
}


.subtitle{
 color:#f0dfff;
 font-size:clamp(11px,3vw,14px);
 line-height:1.3;
 flex-shrink:0;
 text-shadow:
  0 0 6px rgba(255,75,210,.55),
  0 0 12px rgba(125,90,255,.4);
}



.garland{
 display:flex;
 justify-content:space-around;
 align-items:flex-start;
 width:min(94%,420px);
 height:20px;
 position:relative;
 border-top:2px solid #a34bff;
 border-radius:0 0 50% 50%;
 flex-shrink:0;
 margin:2px auto 3px;
 padding:0 8px;
}


.bulb{
 position:relative;
 width:8px;
 height:11px;
 flex-shrink:0;
 margin-top:5px;
 border-radius:50%;
 background:#f0d7a2;
 box-shadow:
  0 0 5px rgba(240,215,162,.8),
  0 0 12px rgba(212,177,112,.45);
 animation:blink 2.4s infinite alternate;
}

.bulb:nth-child(even){
 margin-top:10px;
 animation-delay:.8s;
}

.bulb:nth-child(3n){
 background:#c9a9d8;
 box-shadow:0 0 8px rgba(201,169,216,.55);
}

.bulb:nth-child(2n){background:#b9a0ff;box-shadow:0 0 10px #b9a0ff;animation-delay:.4s}
.bulb:nth-child(3n){background:#ffb9df;box-shadow:0 0 12px #ffb9df;animation-delay:.8s}
@keyframes blink{to{opacity:.45;filter:brightness(.7)}}
.decor{
 position:fixed;z-index:2;pointer-events:none;font-size:25px;
 filter:drop-shadow(0 0 9px #d9a8ff);animation:float 4s ease-in-out infinite;
}
.d1{top:13%;left:7px}.d2{top:24%;right:7px;animation-delay:1s}
.d3{top:48%;left:5px;font-size:22px;animation-delay:2s}
.d4{top:62%;right:8px;font-size:22px;animation-delay:.6s}
.d5{top:78%;left:10px;font-size:24px;animation-delay:1.5s}
.d6{top:86%;right:10px;font-size:23px;animation-delay:2.2s}
@keyframes float{
 0%,100%{transform:translateY(0) rotate(-5deg)}
 50%{transform:translateY(-7px) rotate(7deg)}
}
.ornaments{
 display:flex;justify-content:center;gap:10px;margin:2px auto;
 font-size:clamp(15px,4vw,21px);
 filter:drop-shadow(0 0 7px #d9b6ff);flex-shrink:0;
}


.wheel-wrap{
 position:relative;
 width:min(86vw,40dvh,380px);
 max-width:380px;
 margin:2px auto;
 flex-shrink:0;
 filter:drop-shadow(0 5px 16px rgba(0,0,0,.5));
}

.wheel-wrap::before,
.wheel-wrap::after{
 content:"✦  ❄  ✧";
 position:absolute;
 color:#e8c98f;
 font-size:19px;
 letter-spacing:13px;
 text-shadow:0 0 10px rgba(232,201,143,.8);
 pointer-events:none;
 z-index:3;
 white-space:nowrap;
}

.wheel-wrap::before{
 top:5%;
 left:-8%;
 transform:rotate(-18deg);
}

.wheel-wrap::after{
 bottom:5%;
 right:-8%;
 transform:rotate(18deg);
}

.wheel-frame{
 border:5px solid transparent;
 border-radius:50%;
 padding:5px;
 background:
  linear-gradient(#10091d,#10091d) padding-box,
  conic-gradient(
   from 0deg,
   #ff38bd,
   #8c35ff,
   #24c8ff,
   #a52bff,
   #ff38bd
  ) border-box;
 box-shadow:
  0 0 0 2px #211034,
  0 0 9px rgba(255,56,189,.65),
  0 0 19px rgba(140,53,255,.55),
  0 0 30px rgba(36,200,255,.25),
  0 8px 24px rgba(0,0,0,.5);
}


svg{
 width:100%;
 display:block;
 overflow:visible;
}

#wheel{
 transform-origin:200px 200px;
 transform-box:view-box;
 transition:transform 9s cubic-bezier(.12,.72,.16,1);
 will-change:transform;
 backface-visibility:hidden;
}



#wheel .sector{
 stroke:#f5caff;
 stroke-width:1.8;
 filter:
  drop-shadow(0 0 3px rgba(255,90,220,.75))
  drop-shadow(0 0 7px rgba(125,90,255,.55));
}




#wheel .prize-label{
 fill:#FFFFFF;
 text-anchor:middle;
 font-family:Arial,sans-serif;
 font-weight:400;
 letter-spacing:0;
 stroke:none;
 stroke-width:0;
 paint-order:normal;
 filter:drop-shadow(0 0 2px rgba(255,255,255,.25));
}



#wheel .center{
 fill:#160d25;
 stroke:#e83dce;
 stroke-width:3;
 filter:
  drop-shadow(0 0 5px rgba(255,55,195,.8))
  drop-shadow(0 0 10px rgba(137,55,255,.65));
}


.pointer{
 position:absolute;
 z-index:4;
 top:-13px;
 left:50%;
 transform:translateX(-50%);
 width:0;
 height:0;
 border-left:15px solid transparent;
 border-right:15px solid transparent;
 border-top:31px solid #e3c58f;
 filter:drop-shadow(0 2px 3px rgba(0,0,0,.6));
}

button{
 border:1px solid #f0d5ff;border-radius:30px;color:#29113b;
 font-size:16px;font-weight:bold;padding:12px 22px;cursor:pointer;
 box-shadow:0 0 18px #d9a2ff88,inset 0 1px 3px #fff;
 transition:transform .15s,filter .15s;
}
button:active{transform:scale(.97)}
button:disabled{opacity:.55;cursor:default}



#spinButton,#openBookingButton,#shareButton{
 display:block;
 width:min(78%,290px);
 min-width:0;
 min-height:32px;
 height:auto;
 box-sizing:border-box;
 margin:2px auto;
 padding:6px 12px;
 flex-shrink:0;
 align-self:center;
 border:1px solid rgba(255,190,235,.75);
 border-radius:14px;
 background:linear-gradient(110deg,
  rgba(255,125,205,.72),
  rgba(225,105,205,.58),
  rgba(180,125,255,.55));
 color:#fff7ff;
 box-shadow:
  0 0 7px rgba(255,130,210,.5),
  0 0 17px rgba(255,90,195,.35),
  inset 0 1px 5px rgba(255,255,255,.3);
 backdrop-filter:blur(8px);
 font-size:12px;
 font-weight:700;
}



.note{color:#d8c1ed;font-size:10px;margin:0;flex-shrink:0}
#status{min-height:16px;color:#f0d5ff;font-size:12px;margin:0;flex-shrink:0}
.overlay{
 display:none;position:fixed;inset:0;background:rgba(5,2,14,.88);z-index:30;
 align-items:center;justify-content:center;padding:12px;
}
.modal{
 width:min(100%,340px);max-height:calc(100dvh - 24px);overflow-y:auto;
 padding:42px 17px 17px;
 background:radial-gradient(ellipse at top,#49236c,#21102f 58%,#0d0718);
 border:1px solid #b66cff;border-radius:20px;
 box-shadow:0 0 18px rgba(175,70,255,.55),0 0 38px rgba(70,150,255,.2);
 position:relative;
}
.modal h2{color:#f1ddff;font-size:clamp(18px,5vw,22px);line-height:1.2;text-shadow:0 0 8px rgba(190,120,255,.55);margin:10px 0}
.modal .prize{font-size:clamp(17px,4.5vw,20px);font-weight:bold;margin:12px 0;color:#fff0ff;overflow-wrap:anywhere}
.code{padding:10px;border:1px dashed #b78aff;border-radius:11px;font-size:clamp(17px,4vw,20px);letter-spacing:1px;margin:12px 0;color:#f7d9ff;overflow-wrap:anywhere}
.modal p{line-height:1.4;color:#ead9f5;font-size:12px;margin:10px 0}
.modal button{width:100%;margin-top:8px;font-size:13px;padding:10px 12px;border-radius:12px}
.close-modal{
 position:absolute;right:9px;top:8px;width:32px!important;height:32px;
 padding:0!important;margin:0!important;border-radius:50%;
 background:rgba(255,255,255,.08)!important;border:1px solid #b88aff!important;
 color:#fff!important;font-size:21px!important;box-shadow:none!important;
}
a{color:#d8b7ff}
a{color:#f2d69e}

/* Запись */
#bookingSection{
 display:none;
 position:fixed;
 inset:0;
 z-index:8;
 width:100%;
 height:100dvh;
 max-height:100dvh;
 box-sizing:border-box;
 overflow:hidden;
 overscroll-behavior:contain;
 margin:0 auto;
 padding:calc(5px + env(safe-area-inset-top)) 10px calc(5px + env(safe-area-inset-bottom));
 background:radial-gradient(ellipse at 50% 10%,#493064 0%,#241433 48%,#10091c 100%);
 color:#fff;
 text-align:left;
}

.booking-inner{
 width:100%;
 max-width:440px;
 min-height:0;
 height:100%;
 box-sizing:border-box;
 margin:0 auto;
 padding:5px 10px 8px;
 display:flex;
 flex-direction:column;
 justify-content:flex-start;
 gap:3px;
 overflow:hidden;
}
#bookingSection h2,
#bookingSection p{
 text-align:center;
}

#bookingSection h2{
 color:#f3d6ff;
 text-shadow:0 0 12px #d59cff;
 font-size:16px;
 margin:1px 0;
 flex-shrink:0;
}

#bookingSection p{
 color:#ead8ff;
 font-size:11px;
 margin:1px 0 2px;
 flex-shrink:0;
}

#bookingSection label:not(.service-option){
 display:block;
 margin:2px 0 1px;
 color:#f3dcff;
 font-weight:bold;
 font-size:11px;
 flex-shrink:0;
}

#bookingServices{
 display:grid;
 grid-template-columns:1fr 1fr;
 gap:4px;
 flex-shrink:0;
}

#bookingSection .service-option{
 display:flex!important;
 align-items:center;
 gap:6px;
 min-height:28px;
 padding:4px 6px;
 margin:0!important;
 border:1px solid #9c70bb;
 border-radius:9px;
 background:#ffffff12;
 font-size:11px;
 line-height:1.15;
 font-weight:normal!important;
}

#bookingSection .service-option input{
 width:15px!important;
 height:15px;
 margin:0!important;
 accent-color:#d5a9f3;
 flex-shrink:0;
}

#bookingSection select,
#bookingSection input[type="date"]{
 width:100%;
 min-height:23px;
 box-sizing:border-box;
 padding:5px 8px;
 margin:1px 0;
 border-radius:9px;
 border:1px solid #bd8be0;
 background:#f8efff;
 color:#32164b;
 font-size:12px;
 flex-shrink:0;
}

#bookingSection button{
 width:100%;
 margin-top:3px;
}


#sendBookingButton{
 background:linear-gradient(135deg,#d9bd86,#b58a54);
 color:#1b1020;
 border:1px solid #f1d9a8;
 border-radius:12px;
 box-shadow:0 4px 16px rgba(205,166,103,.22);
 min-height:36px;
 padding:7px 12px;
 font-size:12px;
 font-weight:600;
 letter-spacing:.3px;
 flex-shrink:0;
}

/* Календарь */
.booking-calendar{
 width:100%;
 max-width:100%;
 box-sizing:border-box;
 padding:3px;
 border:1px solid #9c70bb;
 border-radius:9px;
 background:#ffffff0d;
 flex-shrink:0;
}

.calendar-header{
 display:grid;
 grid-template-columns:34px minmax(0,1fr) 34px;
 align-items:center;
 gap:6px;
 margin-bottom:6px;
 flex-shrink:0;
}

.calendar-header button{
 width:32px!important;
 height:30px;
 margin:0!important;
 padding:0!important;
 border-radius:9px;
 background:rgba(35,22,44,.9);
 color:#e4c58e;
 border:1px solid rgba(212,177,112,.55);
 box-shadow:none;
 font-size:19px;
}

#calendarMonth{
 text-align:center;
 font-size:11px;
 font-weight:bold;
 color:#fff0ff;
}

.calendar-weekdays,
.calendar-days{
 display:grid;
 grid-template-columns:repeat(7,minmax(0,1fr));
 gap:4px;
 text-align:center;
}

.calendar-weekdays{
 margin-bottom:5px;
 color:#d5bd91;
 font-size:11px;
}

.calendar-day{
 width:100%!important;
 min-width:0!important;
 height:23px;
 margin:0!important;
 padding:0!important;
 border-radius:7px!important;
 background:rgba(255,255,255,.035);
 color:#e4d8e9;
 border:1px solid rgba(201,166,107,.13);
 box-shadow:none;
 font-size:11px;
}

.calendar-day.available{
 background:rgba(91,52,115,.35);
 color:#f0d7a2;
 border:1px solid rgba(201,166,107,.55);
 box-shadow:0 0 8px rgba(135,79,165,.16);
}

.calendar-day.selected{
 background:linear-gradient(135deg,#d9bd86,#a77b45);
 color:#160e19;
 border:1px solid #f4dfb2;
 box-shadow:0 0 12px rgba(218,184,124,.35);
}

.calendar-day:disabled{
 opacity:.22;
}

.calendar-day.empty{
 visibility:hidden;
}

/* Свободное время */
#bookingSlots{
 margin-top:5px;
 display:flex;
 flex-wrap:wrap;
 justify-content:center;
 gap:7px;
 flex-shrink:0;
 padding:3px;
}

#bookingSlots{
 margin-top:2px;
 display:flex;
 flex-wrap:wrap;
 justify-content:center;
 align-content:flex-start;
 gap:5px;
 flex:1 1 auto;
 min-height:45px;
 overflow-y:auto;
 overflow-x:hidden;
 padding:3px;
}

#bookingStatus{
 margin-top:2px;
 text-align:center;
 line-height:1.2;
 color:#f5dcff;
 font-size:10px;
 flex-shrink:0;
margin-top:4px;
position:relative;
z-index:2;
}

/* Конфетти */
#celebration{
 position:fixed;
 inset:0;
 pointer-events:none;
 z-index:20;
 overflow:hidden;
 display:none;
}

.confetti{
 position:absolute;
 top:-25px;
 animation:confettiFall linear forwards;
 text-shadow:0 0 10px currentColor;
}

@keyframes confettiFall{
 0%{transform:translateY(-20px) rotate(0deg) scale(.5);opacity:1}
 100%{transform:translateY(110vh) rotate(700deg) scale(1.2);opacity:0}
}
@media(max-height:700px){
.page{justify-content:flex-start;gap:5px;padding-top:2px;padding-bottom:3px}
 .garland{height:12px}.ornaments{font-size:14px;margin:0}
 h1{font-size:17px}.subtitle{font-size:11px}
.wheel-wrap{width:min(88vw,43dvh,380px);max-width:380px;margin:3px auto;flex-shrink:0}
 #spinButton,#openBookingButton{padding:10px 18px;font-size:14px}
 .decor{display:none}
 #bookingSection{padding-top:calc(4px + env(safe-area-inset-top));padding-bottom:calc(4px + env(safe-area-inset-bottom))}
 #bookingSection h2{font-size:18px}
 #bookingSection p{font-size:11px;margin:0}
 #bookingSection label:not(.service-option){margin:2px 0 1px;font-size:12px}
 #bookingSection .service-option{min-height:34px;padding:4px 6px;font-size:11px}
 #bookingSection select,#bookingSection input[type="date"]{min-height:35px;padding:6px 9px;font-size:13px}
 #bookingSlots{max-height:65px}
 #bookingSection #sendBookingButton{min-height:39px;padding:8px}
}
@media(prefers-reduced-motion:reduce){
 *,*:before,*:after{animation-duration:.01ms!important;transition-duration:.01ms!important}
}

/* Нижнее меню Dark Luxury */
.bottom-nav{
 position:fixed;
 bottom:0;
 left:0;
 right:0;
 z-index:20;
 display:grid;
 grid-template-columns:repeat(4,minmax(0,1fr));
 padding:10px 8px calc(10px + env(safe-area-inset-bottom));
 background:rgba(7,5,10,.96);
 border-top:1px solid rgba(212,177,112,.55);
 box-shadow:0 -5px 28px rgba(111,55,150,.22);
 backdrop-filter:blur(18px);
}

.bottom-nav button{
 min-width:0;
 width:100%;
 background:transparent;
 border:0;
 box-shadow:none;
 color:#a99daf;
 border-radius:12px;
 padding:9px 0;
min-height:54px;
 margin:0;
 font-size:clamp(9px,2.8vw,11px);
 display:flex;
 flex-direction:column;
 align-items:center;
 justify-content:center;
 gap:5px;
 white-space:nowrap;
}

.bottom-nav button .nav-icon{
  width:27px;
  height:27px;
  display:flex;
  align-items:center;
  justify-content:center;
  color:#e4bd79;
  filter:drop-shadow(0 0 5px rgba(228,189,121,.3));
}

.bottom-nav button .nav-icon svg{
  width:100%;
  height:100%;
  display:block;
}

#navPrizes .nav-icon,
#navCabinet .nav-icon{
  color:#c69be8;
  filter:drop-shadow(0 0 6px rgba(198,155,232,.4));
}

.bottom-nav button.active{
  color:#fff0d2;
}

.bottom-nav button.active .nav-icon{
  filter:drop-shadow(0 0 8px currentColor);
}

.bottom-nav button.active .nav-icon{
  color:#f0d7a2;
  filter:drop-shadow(0 0 5px rgba(220,180,110,.45));
}

.bottom-nav button.active{
 color:#e4bd7b;
 text-shadow:0 0 12px #a84cff;
 background:#7228a522;
}
#clientCabinet{
 position:relative;
 width:100%;
 height:100dvh;
 min-height:0;
 overflow:hidden;
 padding-bottom:calc(68px + env(safe-area-inset-bottom));
}

/* ANDREEVA — Luxury Client Cabinet */

.cabinet-inner{
 gap:14px;
 padding-top:14px;
}

.cabinet-back{
 align-self:flex-start;
 width:auto;
 padding:8px 14px;
 margin:0;
 background:rgba(255,255,255,.035);
 border:1px solid rgba(212,177,112,.35);
 color:#e4c58e;
 border-radius:12px;
 box-shadow:none;
 font-size:12px;
}

.cabinet-heading{
 text-align:center;
 padding:8px 0 4px;
}

.cabinet-eyebrow{
 color:#c9a66b;
 font-size:10px;
 letter-spacing:4px;
}

.cabinet-heading h2{
 color:#f0dfc2;
 font-family:Georgia,serif;
 font-size:25px;
 font-weight:400;
 margin:8px 0;
}

.cabinet-divider{
 width:65px;
 height:1px;
 margin:12px auto;
 background:linear-gradient(90deg,transparent,#d9bd86,transparent);
}

.cabinet-heading p{
 color:#b9aabd;
 font-size:12px;
}

.cabinet-balance-card{
 position:relative;
 overflow:hidden;
 text-align:center;
 padding:22px 16px;
 border:1px solid rgba(212,177,112,.55);
 border-radius:20px;
 background:linear-gradient(145deg,#392b42,#1a1420 75%);
 box-shadow:0 8px 25px rgba(0,0,0,.3);
}

.cabinet-card-label{
 color:#d5bd91;
 font-size:10px;
 letter-spacing:3px;
}

.cabinet-balance-icon{
 width:35px;
 height:35px;
 margin:12px auto;
 color:#e3c58f;
}

.cabinet-balance-icon svg{
 width:100%;
 height:100%;
}

.cabinet-balance-value{
 color:#f3dfb8;
 font-family:Georgia,serif;
 font-size:23px;
 font-weight:600;
 overflow-wrap:anywhere;
}

.cabinet-balance-caption{
 color:#c5b2ca;
 font-size:12px;
 margin-top:5px;
 letter-spacing:1px;
}

.cabinet-card-footnote{
 color:#d0b989;
 font-size:11px;
 margin-top:12px;
}

.cabinet-section{
 width:100%;
}

.cabinet-section-heading{
 display:flex;
 align-items:center;
 justify-content:center;
 gap:10px;
 margin:8px 0 12px;
}

.cabinet-section-heading h3{
 color:#e5c994;
 font-family:Georgia,serif;
 font-size:16px;
 font-weight:400;
 white-space:nowrap;
}

.cabinet-section-line{
 height:1px;
 flex:1;
 background:linear-gradient(90deg,transparent,rgba(201,166,107,.55));
}

.cabinet-section-line:last-child{
 transform:rotate(180deg);
}

#cabinetBonusHistory,
#cabinetBookingHistory{
 display:flex;
 flex-direction:column;
 gap:9px;
}

#cabinetBonusHistory .notice,
#cabinetBookingHistory .notice{
 margin:0;
 padding:13px;
 border:1px solid rgba(201,166,107,.25);
 border-radius:13px;
 background:linear-gradient(120deg,rgba(54,39,62,.75),rgba(22,17,28,.9));
 color:#e8dce9;
 font-size:12px;
 line-height:1.7;
 overflow-wrap:anywhere;
}

#cabinetBonusHistory small{
 color:#c9a66b;
}

.cabinet-footer{
 text-align:center;
 color:#9c8464;
 font-size:9px;
 letter-spacing:3px;
 padding:12px 0 20px;
}

/* NEON PURPLE / BLUE — мобильная компоновка */
h1{
 margin:0 0 1px; color:#d9b8ff; letter-spacing:2.5px;
 text-shadow:0 0 5px rgba(173,112,255,.32),0 0 12px rgba(126,74,210,.22);
 transform:translateY(-3px);font-weight:500;
}
 .subtitle{
 color:#e0d1f6;text-shadow:0 0 7px rgba(110,135,255,.22);
 display:flex;flex-direction:column;align-items:center;gap:5px;
 width:min(94%,420px);margin:3px auto 4px;
 }
.subtitle-main{
 display:inline-block;padding:7px 13px;border-radius:13px;
 color:#fff7ff;font-size:clamp(14px,3.8vw,18px);font-weight:800;
 letter-spacing:.25px;line-height:1.25;
 background:linear-gradient(100deg,rgba(117,67,190,.34),rgba(70,105,205,.27),rgba(181,74,191,.30));
 border:1px solid rgba(202,170,255,.58);
 box-shadow:0 0 8px rgba(155,91,255,.28),0 0 17px rgba(76,127,255,.18),inset 0 1px 5px rgba(255,255,255,.09);
 text-shadow:0 0 7px rgba(205,166,255,.55),0 0 15px rgba(110,145,255,.35);
 }
.subtitle-prompt{
 display:block;color:#e8dcff;font-size:clamp(10px,2.9vw,13px);
 line-height:1.25;text-shadow:0 0 7px rgba(110,135,255,.25);
 }
.page{gap:1px;padding:2px 0 calc(68px + env(safe-area-inset-bottom));}
.garland{margin:0 auto 1px;height:15px;border-color:#8051d5}
.ornaments{color:#a9a0ff;text-shadow:0 0 8px rgba(85,145,255,.75);font-size:14px;margin:1px auto}
.wheel-wrap{width:min(82vw,37dvh,360px);margin:2px auto 0;}
.wheel-wrap::before,.wheel-wrap::after{color:#7b9cff;text-shadow:0 0 9px #367dff;opacity:.8}
.wheel-frame{
 border:5px solid transparent;padding:4px;
 background:linear-gradient(#0b0718,#0b0718) padding-box,
 conic-gradient(from 0deg,#a84cff,#4d8dff,#e34dff,#7c4cff,#36c9ff,#a84cff) border-box;
 box-shadow:0 0 0 2px #160d2b,0 0 8px rgba(166,70,255,.9),0 0 19px rgba(83,111,255,.75),0 0 32px rgba(46,156,255,.36),0 8px 24px #0009;
}
#wheel .sector{stroke:rgba(224,195,255,.72);stroke-width:1.5;filter:drop-shadow(0 0 3px rgba(132,86,255,.65)) drop-shadow(0 0 7px rgba(51,125,255,.28))}
#wheel .prize-label{fill:#fff4ff;stroke:#1a1030;stroke-width:1.5px;filter:drop-shadow(0 0 4px rgba(120,151,255,.72));font-family:Arial,sans-serif;font-weight:700}
#wheel .center{fill:#10091e;stroke:#b45aff;stroke-width:3;filter:drop-shadow(0 0 5px #b34cff) drop-shadow(0 0 13px #477dff)}
.pointer{border-top-color:#bd8cff;filter:drop-shadow(0 0 5px #9b5cff) drop-shadow(0 0 9px #3e8cff)}
#spinButton,#openBookingButton,#shareButton{
 width:min(76%,280px);min-height:34px;padding:7px 14px;margin:0 auto;
 border:1px solid rgba(202,170,255,.78);border-radius:13px;
 background:linear-gradient(105deg,rgba(74,123,255,.82),rgba(145,91,255,.82),rgba(194,105,255,.78));
 color:#fff;font-size:12px;font-weight:700;
 box-shadow:0 0 8px rgba(116,115,255,.55),0 0 17px rgba(143,76,255,.45),inset 0 1px 5px #ffffff55;
}
#spinButton{margin-top:5px;margin-bottom:3px}
#openBookingButton{margin-top:5px}
#shareButton{margin-top:6px}
#status{font-size:10px;min-height:12px}
.note{font-size:9px}
.christmas-item{
 opacity:.8;
 filter:drop-shadow(0 0 5px rgba(87,145,255,.85)) drop-shadow(0 0 11px rgba(75,95,255,.55)) drop-shadow(0 0 15px rgba(166,75,255,.3));
}
/* Декор держим по краям и выше колеса */
.tree-a{top:8%;left:3%;font-size:21px}.star-a{top:11%;right:5%;font-size:18px}
.candy-a{top:25%;left:2%;font-size:18px}.snow-a{top:29%;right:3%;font-size:17px}
.tree-b{bottom:12%;right:4%;font-size:20px}.star-b{top:18%;left:8%;font-size:18px}
.candy-b{top:31%;left:4%;font-size:18px}.bow-a{top:16%;right:4%;font-size:19px}
.star-c{top:7%;right:28%;font-size:17px}.snow-b{top:32%;left:20%;font-size:15px}
.gift-a{top:8%;left:22%;font-size:17px}.bell-a{top:23%;left:5%;font-size:17px}
.ball-a{top:27%;right:7%;font-size:17px}.candy-c{bottom:11%;right:18%;font-size:18px}
.snow-c{top:6%;left:44%;font-size:15px}.star-d{top:34%;left:8%;font-size:16px}
.gift-b{bottom:10%;left:20%;font-size:17px}.snow-d{top:35%;right:18%;font-size:16px}
.bottom-nav{
 grid-template-columns:repeat(3,minmax(0,1fr));padding:7px 10px calc(7px + env(safe-area-inset-bottom));
 background:rgba(7,4,16,.97);border-top:1px solid rgba(169,112,255,.48);
 box-shadow:0 -5px 25px rgba(108,69,255,.2);
}
.bottom-nav button{min-height:52px;padding:5px 0;color:#c5b4db;font-size:11px;gap:3px}
.bottom-nav button .nav-icon{width:27px;height:27px;color:#d18cff;filter:drop-shadow(0 0 5px rgba(188,104,255,.65)) drop-shadow(0 0 10px rgba(69,137,255,.35))}
.bottom-nav button.active{color:#ffe2ff;background:rgba(166,92,255,.13);text-shadow:0 0 9px rgba(205,125,255,.65)}
.bottom-nav button.active .nav-icon{color:#ff9bf0;filter:drop-shadow(0 0 7px #d65cff) drop-shadow(0 0 13px #4c9dff)}
#clientCabinet{height:100dvh;overflow-y:auto;padding:10px 12px calc(76px + env(safe-area-inset-bottom));}
.cabinet-inner{height:auto;min-height:100%;max-width:480px;margin:0 auto;overflow:visible;gap:10px;padding:5px 4px 18px}
.cabinet-back{border-color:rgba(183,125,255,.5);color:#e4caff;background:rgba(140,90,255,.12)}
.cabinet-heading h2{color:#e5caff;text-shadow:0 0 9px rgba(168,104,255,.35)}
.cabinet-eyebrow{color:#bd8cff}
.cabinet-divider{background:linear-gradient(90deg,transparent,#a66cff,transparent)}
.cabinet-balance-card{border-color:rgba(171,113,255,.65);background:linear-gradient(145deg,#30204b,#130d25 78%);box-shadow:0 0 18px rgba(117,67,255,.2)}
.cabinet-card-label,.cabinet-card-footnote{color:#d0b5ff}
.cabinet-balance-icon{display:grid;place-items:center;border:1px solid #bd8cff;border-radius:50%;background:radial-gradient(circle,#7345a9,#1c1030);color:#fff;font-size:17px;font-weight:700;box-shadow:0 0 12px #925cff}
.cabinet-balance-value{color:#f1ddff;font-size:20px}
.cabinet-section-heading h3{color:#dfc5ff}
.cabinet-section-line{background:linear-gradient(90deg,transparent,rgba(174,122,255,.65))}
#cabinetBonusHistory .notice,#cabinetBookingHistory .notice{border-color:rgba(162,116,255,.35);background:linear-gradient(120deg,rgba(52,35,78,.82),rgba(18,12,32,.94));}
.cabinet-footer{color:#a98bcb}
#bookingSection{background:radial-gradient(ellipse at 50% 10%,#342052 0%,#1b1030 50%,#080612 100%)}
#bookingSlots{border:1px solid rgba(161,116,255,.35);border-radius:10px}
#bookingSection .service-option{border-color:#8057b6;background:rgba(151,103,220,.1)}
#bookingSection select,#bookingSection input[type="date"]{border-color:#a47ad7}
#sendBookingButton{background:linear-gradient(105deg,#4c8cff,#9065e8,#c477ed);color:#fff;border-color:#c5a5ff;box-shadow:0 0 12px rgba(117,112,255,.35)}
@media(max-height:740px){
 .page{gap:0;padding-top:1px;padding-bottom:calc(62px + env(safe-area-inset-bottom))}
 .garland{height:11px;margin:0 auto}.ornaments{font-size:11px;margin:0}
 h1{font-size:17px}.subtitle{font-size:10px;line-height:1.2}
 .wheel-wrap{width:min(76vw,34dvh,330px);margin:1px auto 0}
 #spinButton,#openBookingButton,#shareButton{min-height:30px;padding:5px 12px;font-size:11px}
 #spinButton{margin-top:3px}#openBookingButton{margin-top:3px}#shareButton{margin-top:4px}
 #bookingSection h2{font-size:16px}
 #bookingSection .service-option{min-height:29px;padding:3px 5px}
 #bookingSection select,#bookingSection input[type="date"]{min-height:27px;padding:4px 7px}
 #bookingSlots{max-height:none;min-height:35px}
}


/* Кнопки: компактная группа с мягкой розовой неоновой обводкой */
#spinButton,#openBookingButton,#shareButton{
 width:min(77%,286px);
 min-height:36px;
 padding:7px 14px;
 margin-left:auto;
 margin-right:auto;
 font-size:12px;
 font-weight:700;
 letter-spacing:.25px;
 border:1.5px solid rgba(255,132,213,.96);
 border-radius:13px;
 background:linear-gradient(105deg,rgba(74,112,235,.88),rgba(139,83,225,.9),rgba(190,91,190,.88));
 color:#fff8ff;
 box-shadow:
  0 0 5px rgba(255,105,205,.72),
  0 0 12px rgba(255,72,190,.48),
  0 0 20px rgba(151,82,255,.25),
  inset 0 1px 5px rgba(255,255,255,.28);
}
#spinButton{margin-top:8px;margin-bottom:4px}
#openBookingButton{margin-top:6px}
#shareButton{margin-top:6px}
#spinButton:active,#openBookingButton:active,#shareButton:active{
 box-shadow:0 0 8px rgba(255,105,205,.8),0 0 16px rgba(255,72,190,.55),inset 0 1px 5px rgba(255,255,255,.3);
}
@media(max-height:740px){
 #spinButton,#openBookingButton,#shareButton{
  width:min(77%,286px);
  min-height:33px;
  padding:6px 12px;
  font-size:11px;
 }
 #spinButton{margin-top:6px;margin-bottom:3px}
 #openBookingButton{margin-top:4px}
 #shareButton{margin-top:4px}
}


/* Хаотичное плавание праздничных эмодзи по всему экрану */
.christmas-overlay{
 position:fixed;
 inset:0;
 overflow:hidden;
 pointer-events:none;
 z-index:2;
}
.christmas-item{
 will-change:auto;
 animation:emojiDrift var(--drift-duration,34s) ease-in-out infinite alternate;
 animation-delay:var(--drift-delay,0s);
}
.christmas-item:nth-child(1){--drift-x:24vw;--drift-y:27vh;--drift-duration:32s;--drift-delay:-7s}
.christmas-item:nth-child(2){--drift-x:-28vw;--drift-y:22vh;--drift-duration:27s;--drift-delay:-12s}
.christmas-item:nth-child(3){--drift-x:31vw;--drift-y:-25vh;--drift-duration:37s;--drift-delay:-4s}
.christmas-item:nth-child(4){--drift-x:-24vw;--drift-y:-30vh;--drift-duration:29s;--drift-delay:-9s}
.christmas-item:nth-child(5){--drift-x:-30vw;--drift-y:25vh;--drift-duration:36s;--drift-delay:-15s}
.christmas-item:nth-child(6){--drift-x:27vw;--drift-y:-22vh;--drift-duration:26s;--drift-delay:-5s}
.christmas-item:nth-child(7){--drift-x:25vw;--drift-y:30vh;--drift-duration:34s;--drift-delay:-11s}
.christmas-item:nth-child(8){--drift-x:-26vw;--drift-y:26vh;--drift-duration:31s;--drift-delay:-3s}
.christmas-item:nth-child(9){--drift-x:20vw;--drift-y:32vh;--drift-duration:39s;--drift-delay:-14s}
.christmas-item:nth-child(10){--drift-x:-30vw;--drift-y:-24vh;--drift-duration:27s;--drift-delay:-8s}
.christmas-item:nth-child(11){--drift-x:28vw;--drift-y:24vh;--drift-duration:36s;--drift-delay:-17s}
.christmas-item:nth-child(12){--drift-x:25vw;--drift-y:-29vh;--drift-duration:29s;--drift-delay:-6s}
.christmas-item:nth-child(13){--drift-x:-29vw;--drift-y:28vh;--drift-duration:41s;--drift-delay:-13s}
.christmas-item:nth-child(14){--drift-x:30vw;--drift-y:-26vh;--drift-duration:32s;--drift-delay:-2s}
.christmas-item:nth-child(15){--drift-x:-22vw;--drift-y:30vh;--drift-duration:27s;--drift-delay:-10s}
.christmas-item:nth-child(16){--drift-x:27vw;--drift-y:-27vh;--drift-duration:37s;--drift-delay:-16s}
.christmas-item:nth-child(17){--drift-x:-25vw;--drift-y:-28vh;--drift-duration:31s;--drift-delay:-5s}
.christmas-item:nth-child(18){--drift-x:23vw;--drift-y:27vh;--drift-duration:34s;--drift-delay:-12s}
@keyframes emojiDrift{
  0%{
    transform:translate3d(0,0,0) rotate(-4deg);
  }
  50%{
    transform:translate3d(
      calc(var(--drift-x,20vw) * .12),
      calc(var(--drift-y,24vh) * .12),
      0
    ) rotate(4deg);
  }
  100%{
    transform:translate3d(0,0,0) rotate(-4deg);
  }
}
@media(prefers-reduced-motion:reduce){.christmas-item{animation:none!important}}


/* Праздничные эмодзи медленнее и находятся позади интерфейса и колеса */
.christmas-overlay{z-index:0}
.christmas-item{
 animation-duration:calc(var(--drift-duration,34s) * 3.5) !important;
 animation-timing-function:linear !important;
}

/* Гирлянда мягко переливается нежными оттенками палитры */
.bulb{
 background:#d8b8ff;
 box-shadow:0 0 5px rgba(216,184,255,.72),0 0 11px rgba(174,132,255,.42);
 animation:garlandPastel 3.8s ease-in-out infinite;
}
.bulb:nth-child(2n){animation-delay:.45s}
.bulb:nth-child(3n){animation-delay:.9s}
.bulb:nth-child(4n){animation-delay:1.35s}
.bulb:nth-child(5n){animation-delay:1.8s}
@keyframes garlandPastel{
 0%,100%{
  background:#c9b2ff;
  box-shadow:0 0 5px rgba(201,178,255,.8),0 0 12px rgba(155,119,255,.42);
  opacity:.78;
 }
 25%{
  background:#ffb9df;
  box-shadow:0 0 6px rgba(255,185,223,.85),0 0 14px rgba(255,112,197,.45);
  opacity:1;
 }
 50%{
  background:#a9d8ff;
  box-shadow:0 0 6px rgba(169,216,255,.9),0 0 14px rgba(91,160,255,.48);
  opacity:.86;
 }
 75%{
  background:#d7c5ff;
  box-shadow:0 0 6px rgba(215,197,255,.85),0 0 14px rgba(174,128,255,.45);
  opacity:1;
 }
}


/* Финальная мобильная компоновка: весь экран без прокрутки */
html,body{
 height:100%;
 min-height:100%;
 overflow:hidden;
 overscroll-behavior:none;
}
#homeScreen.page{
 height:100svh;
 min-height:0;
 max-height:100svh;
 box-sizing:border-box;
 display:flex;
 flex-direction:column;
 justify-content:space-evenly;
 align-items:center;
 gap:0;
 overflow:hidden;
 padding:calc(2px + env(safe-area-inset-top)) 0 calc(66px + env(safe-area-inset-bottom));
}
#homeScreen .garland{flex:0 0 12px;height:12px;margin:0 auto}
#homeScreen h1{flex:0 0 auto;margin:0;font-size:clamp(16px,4.4vw,21px);line-height:1.15}
#homeScreen .subtitle{flex:0 0 auto;max-width:94%;margin:0 auto;line-height:1.2}
#homeScreen .subtitle-main{font-size:clamp(13px,3.7vw,16px)}
#homeScreen .subtitle-prompt{font-size:clamp(9px,2.7vw,12px)}
#homeScreen .ornaments{flex:0 0 auto;margin:0 auto;font-size:clamp(10px,2.8vw,13px);line-height:1}
#homeScreen .wheel-wrap{
 flex:0 1 auto;
 width:min(78vw,34svh,340px);
 max-width:340px;
 min-width:0;
 margin:1px auto;
}
#homeScreen .wheel-frame{width:100%}
#homeScreen #wheelDecor{font-size:11px}
#homeScreen #spinButton,#homeScreen #openBookingButton,#homeScreen #shareButton{
 flex:0 0 auto;
 width:min(74%,270px);
 min-height:31px;
 padding:5px 12px;
 font-size:11px;
 line-height:1.15;
}
#homeScreen #spinButton{margin:3px auto 1px}
#homeScreen #openBookingButton{margin:2px auto 0}
#homeScreen #shareButton{margin:2px auto 0}
#homeScreen #status{flex:0 0 auto;min-height:10px;font-size:9px;line-height:1}
#homeScreen .note{flex:0 0 auto;font-size:8px;line-height:1;margin:0}

/* Эмодзи: медленнее, полупрозрачные, но с более выразительным неоновым свечением */
.christmas-item{
 opacity:.56;
 filter:
  drop-shadow(0 0 5px rgba(111,157,255,.95))
  drop-shadow(0 0 11px rgba(142,91,255,.82))
  drop-shadow(0 0 18px rgba(255,105,210,.48));
}
.christmas-item:nth-child(1){--drift-duration:38s}
.christmas-item:nth-child(2){--drift-duration:34s}
.christmas-item:nth-child(3){--drift-duration:43s}
.christmas-item:nth-child(4){--drift-duration:36s}
.christmas-item:nth-child(5){--drift-duration:42s}
.christmas-item:nth-child(6){--drift-duration:35s}
.christmas-item:nth-child(7){--drift-duration:40s}
.christmas-item:nth-child(8){--drift-duration:37s}
.christmas-item:nth-child(9){--drift-duration:45s}
.christmas-item:nth-child(10){--drift-duration:35s}
.christmas-item:nth-child(11){--drift-duration:42s}
.christmas-item:nth-child(12){--drift-duration:37s}
.christmas-item:nth-child(13){--drift-duration:46s}
.christmas-item:nth-child(14){--drift-duration:39s}
.christmas-item:nth-child(15){--drift-duration:35s}
.christmas-item:nth-child(16){--drift-duration:43s}
.christmas-item:nth-child(17){--drift-duration:38s}
.christmas-item:nth-child(18){--drift-duration:41s}
.christmas-item{animation-duration:calc(var(--drift-duration,40s) * 1.9)}

@media(max-height:620px){
 #homeScreen.page{padding-top:1px;padding-bottom:calc(60px + env(safe-area-inset-bottom));}
 #homeScreen .wheel-wrap{width:min(70vw,30svh,285px)}
 #homeScreen .ornaments{font-size:9px}
 #homeScreen #spinButton,#homeScreen #openBookingButton,#homeScreen #shareButton{min-height:28px;padding:4px 10px;font-size:10px}
 #homeScreen .garland{flex-basis:9px;height:9px}
}



/* ===== DARK LUXURY: единый тёмный фон ===== */
body{
 background:
  radial-gradient(ellipse at 50% 42%,rgba(83,35,125,.19) 0%,transparent 48%),
  radial-gradient(ellipse at 0% 12%,rgba(104,35,112,.12),transparent 42%),
  radial-gradient(ellipse at 100% 85%,rgba(48,55,126,.13),transparent 42%),
  radial-gradient(ellipse at 50% 100%,rgba(67,30,104,.14),transparent 45%),
  linear-gradient(145deg,#030208 0%,#090512 48%,#03040b 100%) !important;
 color:#f5edff;
}

/* ===== Снег: бесшовный цикл без горизонтального скачка ===== */
body:before{
 background-size:250px 210px;
 opacity:.24;
 animation:snowfallSmooth 18s linear infinite;
 will-change:background-position;
}
@keyframes snowfallSmooth{
 from{background-position:0 0}
 to{background-position:250px 420px}
}

/* ===== Праздничные элементы: одна плавная анимация ===== */
.christmas-overlay{
 position:fixed;
 inset:0;
 z-index:0;
 overflow:hidden;
 pointer-events:none;
}
.christmas-item{
 opacity:.52;
 will-change:transform,opacity;
 filter:
  drop-shadow(0 0 5px rgba(125,82,190,.9))
  drop-shadow(0 0 12px rgba(91,74,170,.68))
  drop-shadow(0 0 17px rgba(190,91,190,.34));
 animation:christmasDriftSmooth var(--drift-duration,58s) ease-in-out infinite alternate;
 animation-delay:var(--drift-delay,0s);
}
@keyframes christmasDriftSmooth{
 0%{transform:translate3d(0,0,0) rotate(-7deg) scale(.96);opacity:.42}
 25%{transform:translate3d(var(--drift-x,12vw),var(--drift-y,8vh),0) rotate(2deg) scale(1.02);opacity:.56}
 50%{transform:translate3d(calc(var(--drift-x,12vw)*-.45),calc(var(--drift-y,8vh)*.55),0) rotate(7deg) scale(1.04);opacity:.48}
 75%{transform:translate3d(calc(var(--drift-x,12vw)*.35),calc(var(--drift-y,8vh)*-.5),0) rotate(-2deg) scale(1);opacity:.58}
 100%{transform:translate3d(0,0,0) rotate(-7deg) scale(.96);opacity:.42}
}
.christmas-item:nth-child(1){--drift-x:13vw;--drift-y:10vh;--drift-duration:58s}
.christmas-item:nth-child(2){--drift-x:-12vw;--drift-y:9vh;--drift-duration:53s}
.christmas-item:nth-child(3){--drift-x:15vw;--drift-y:-9vh;--drift-duration:64s}
.christmas-item:nth-child(4){--drift-x:-13vw;--drift-y:-10vh;--drift-duration:56s}
.christmas-item:nth-child(5){--drift-x:-14vw;--drift-y:11vh;--drift-duration:62s}
.christmas-item:nth-child(6){--drift-x:12vw;--drift-y:-9vh;--drift-duration:55s}
.christmas-item:nth-child(7){--drift-x:14vw;--drift-y:10vh;--drift-duration:61s}
.christmas-item:nth-child(8){--drift-x:-13vw;--drift-y:9vh;--drift-duration:57s}
.christmas-item:nth-child(9){--drift-x:11vw;--drift-y:12vh;--drift-duration:66s}
.christmas-item:nth-child(10){--drift-x:-14vw;--drift-y:-9vh;--drift-duration:55s}
.christmas-item:nth-child(11){--drift-x:13vw;--drift-y:9vh;--drift-duration:63s}
.christmas-item:nth-child(12){--drift-x:12vw;--drift-y:-11vh;--drift-duration:56s}
.christmas-item:nth-child(13){--drift-x:-14vw;--drift-y:10vh;--drift-duration:65s}
.christmas-item:nth-child(14){--drift-x:14vw;--drift-y:-10vh;--drift-duration:59s}
.christmas-item:nth-child(15){--drift-x:-11vw;--drift-y:11vh;--drift-duration:55s}
.christmas-item:nth-child(16){--drift-x:13vw;--drift-y:-10vh;--drift-duration:64s}
.christmas-item:nth-child(17){--drift-x:-12vw;--drift-y:-9vh;--drift-duration:58s}
.christmas-item:nth-child(18){--drift-x:12vw;--drift-y:10vh;--drift-duration:62s}
/* Дополнительный новогодний декор: бантики, шоколад, ёлочки и леденцы */
.christmas-item:nth-child(19){top:18%;left:76%;font-size:23px;--drift-x:-15vw;--drift-y:13vh;--drift-duration:68s;--drift-delay:-17s}
.christmas-item:nth-child(20){top:43%;left:8%;font-size:22px;--drift-x:13vw;--drift-y:-12vh;--drift-duration:72s;--drift-delay:-29s}
.christmas-item:nth-child(21){top:68%;right:7%;font-size:21px;--drift-x:-12vw;--drift-y:-13vh;--drift-duration:65s;--drift-delay:-21s}
.christmas-item:nth-child(22){top:82%;left:12%;font-size:24px;--drift-x:17vw;--drift-y:-11vh;--drift-duration:74s;--drift-delay:-34s}
.christmas-item:nth-child(23){top:12%;right:17%;font-size:25px;--drift-x:-13vw;--drift-y:14vh;--drift-duration:69s;--drift-delay:-25s}
.christmas-item:nth-child(24){top:57%;left:3%;font-size:22px;--drift-x:16vw;--drift-y:10vh;--drift-duration:71s;--drift-delay:-11s}
.christmas-item:nth-child(25){top:76%;right:8%;font-size:22px;--drift-x:-16vw;--drift-y:-10vh;--drift-duration:67s;--drift-delay:-31s}
.christmas-item:nth-child(26){top:31%;left:88%;font-size:23px;--drift-x:-14vw;--drift-y:12vh;--drift-duration:73s;--drift-delay:-19s}
.christmas-item:nth-child(27){top:91%;left:55%;font-size:21px;--drift-x:12vw;--drift-y:-14vh;--drift-duration:70s;--drift-delay:-37s}
.christmas-item:nth-child(28){top:23%;left:5%;font-size:22px;--drift-x:15vw;--drift-y:12vh;--drift-duration:66s;--drift-delay:-23s}
.christmas-item:nth-child(29){top:61%;right:19%;font-size:23px;--drift-x:-14vw;--drift-y:11vh;--drift-duration:75s;--drift-delay:-15s}
.christmas-item:nth-child(30){top:8%;left:58%;font-size:20px;--drift-x:-12vw;--drift-y:15vh;--drift-duration:72s;--drift-delay:-32s}

/* ===== Колесо: тёмная фиолетовая рамка и границы ===== */
.wheel-wrap{
 filter:drop-shadow(0 8px 18px rgba(0,0,0,.62)) drop-shadow(0 0 13px rgba(93,49,139,.17));
}
.wheel-frame{
 border:5px solid transparent;
 padding:4px;
 background:
  linear-gradient(#080510,#080510) padding-box,
  conic-gradient(from 0deg,#392052,#69418b,#3d285d,#76509a,#332047,#392052) border-box;
 box-shadow:
  0 0 0 2px #10091b,
  0 0 7px rgba(112,67,157,.68),
  0 0 16px rgba(91,53,137,.42),
  0 0 27px rgba(67,43,104,.24),
  0 8px 24px rgba(0,0,0,.62);
}
#wheel .sector{
 stroke:#69468a;
 stroke-width:2;
 stroke-linejoin:round;
 filter:drop-shadow(0 0 2px rgba(117,76,157,.72)) drop-shadow(0 0 5px rgba(83,52,124,.48));
}
#wheel .prize-label{
 fill:#f3eaff;
 stroke:#160d21;
 stroke-width:1.6px;
 paint-order:stroke fill;
 filter:drop-shadow(0 0 3px rgba(169,130,207,.38));
}
#wheel .center{
 fill:#0d0716;
 stroke:#704894;
 stroke-width:3;
 filter:drop-shadow(0 0 5px rgba(126,79,170,.72)) drop-shadow(0 0 11px rgba(82,52,127,.5));
}
.pointer{
 border-top-color:#79549b;
 filter:drop-shadow(0 0 4px rgba(137,91,181,.8)) drop-shadow(0 0 8px rgba(82,52,127,.5));
}
.wheel-wrap::before,.wheel-wrap::after{
 color:#a98bc8;
 text-shadow:0 0 7px rgba(133,91,174,.65);
 opacity:.65;
}
@media(prefers-reduced-motion:reduce){
 body:before,.christmas-item{animation:none!important}
}



/* ===== ФИНАЛЬНАЯ ДОРАБОТКА: НЕОНОВОЕ КОЛЕСО И КОМПАКТНЫЙ ПРОФИЛЬ ===== */
.wheel-wrap{
  filter:
    drop-shadow(0 0 8px rgba(183,72,255,.62))
    drop-shadow(0 0 17px rgba(133,64,255,.48))
    drop-shadow(0 0 25px rgba(255,66,205,.24));
}
.wheel-frame{
  border:5px solid transparent;
  background:
    linear-gradient(#080510,#080510) padding-box,
    conic-gradient(from 0deg,#9b42d7,#d34bd2,#7851df,#4d8fe8,#a34be0,#9b42d7) border-box;
  box-shadow:
    0 0 0 2px rgba(17,8,29,.98),
    0 0 8px rgba(195,83,255,.92),
    0 0 17px rgba(160,70,255,.82),
    0 0 29px rgba(213,62,220,.48),
    0 0 42px rgba(74,119,255,.28),
    0 8px 24px rgba(0,0,0,.62);
}
#wheel .sector{
  stroke:#bd83ed;
  stroke-width:2.2;
  stroke-linejoin:round;
  filter:
    drop-shadow(0 0 3px rgba(198,117,255,.95))
    drop-shadow(0 0 7px rgba(156,91,255,.82))
    drop-shadow(0 0 11px rgba(87,119,255,.35));
}
#wheel .center{
  stroke:#d36bff;
  stroke-width:3.2;
  filter:
    drop-shadow(0 0 6px rgba(211,91,255,.95))
    drop-shadow(0 0 13px rgba(153,76,255,.82))
    drop-shadow(0 0 20px rgba(76,132,255,.4));
}

/* Профиль занимает экран целиком; прокрутка остаётся только внутри списков. */
#clientCabinet{
  position:fixed;
  inset:0;
  z-index:4;
  width:100%;
  height:100dvh;
  min-height:0;
  overflow:hidden;
  padding:calc(env(safe-area-inset-top) + 7px) 12px
          calc(66px + env(safe-area-inset-bottom));
}
#clientCabinet .cabinet-inner{
  width:100%;
  max-width:480px;
  height:100%;
  min-height:0;
  margin:0 auto;
  padding:2px 3px 4px;
  display:flex;
  flex-direction:column;
  gap:6px;
  overflow:hidden;
}
#clientCabinet .cabinet-back{
  flex:0 0 auto;
  min-height:30px;
  padding:5px 11px;
  font-size:11px;
}
#clientCabinet .cabinet-heading{
  flex:0 0 auto;
  padding:0;
}
#clientCabinet .cabinet-eyebrow{
  font-size:8px;
  letter-spacing:3px;
}
#clientCabinet .cabinet-heading h2{
  margin:2px 0;
  font-size:clamp(19px,5vw,23px);
  line-height:1.12;
}
#clientCabinet .cabinet-divider{
  width:48px;
  margin:5px auto;
}
#clientCabinet .cabinet-heading p{
  margin:2px 0 3px;
  font-size:10px;
}
#clientCabinet .cabinet-balance-card{
  flex:0 0 auto;
  padding:9px 12px 8px;
  border-radius:16px;
}
#clientCabinet .cabinet-card-label{
  font-size:9px;
  letter-spacing:2px;
}
#clientCabinet .cabinet-balance-icon{
  width:27px;
  height:27px;
  margin:5px auto;
  font-size:12px;
}
#clientCabinet .cabinet-balance-value{
  font-size:clamp(17px,4.5vw,21px);
  line-height:1.15;
}
#clientCabinet .cabinet-balance-caption{
  margin-top:2px;
  font-size:10px;
}
#clientCabinet .cabinet-card-footnote{
  margin-top:4px;
  font-size:10px;
}
#clientCabinet .cabinet-section{
  flex:1 1 0;
  min-height:0;
  display:flex;
  flex-direction:column;
  overflow:hidden;
}
#clientCabinet .cabinet-section-heading{
  flex:0 0 auto;
  gap:7px;
  margin:3px 0 5px;
}
#clientCabinet .cabinet-section-heading h3{
  margin:0;
  font-size:14px;
}
#clientCabinet #cabinetBonusHistory,
#clientCabinet #cabinetBookingHistory{
  flex:1 1 auto;
  min-height:0;
  overflow-y:auto;
  overscroll-behavior:contain;
  -webkit-overflow-scrolling:touch;
  gap:5px;
  padding:1px 3px 4px;
  scrollbar-width:thin;
  scrollbar-color:rgba(177,117,255,.55) transparent;
}
#clientCabinet #cabinetBonusHistory .notice,
#clientCabinet #cabinetBookingHistory .notice{
  flex:0 0 auto;
  padding:8px 10px;
  border-radius:11px;
  font-size:11px;
  line-height:1.45;
}
#clientCabinet #cabinetBonusHistory small{
  font-size:9px;
}
#clientCabinet .cabinet-footer{
  flex:0 0 auto;
  padding:2px 0 0;
  font-size:8px;
  letter-spacing:2px;
}
@media(max-height:700px){
  #clientCabinet{padding-top:calc(env(safe-area-inset-top) + 4px);padding-bottom:calc(62px + env(safe-area-inset-bottom))}
  #clientCabinet .cabinet-inner{gap:4px}
  #clientCabinet .cabinet-balance-card{padding:6px 10px}
  #clientCabinet .cabinet-heading p{display:none}
  #clientCabinet .cabinet-section-heading{margin:2px 0 3px}
  #clientCabinet .cabinet-section-heading h3{font-size:12px}
  #clientCabinet #cabinetBonusHistory .notice,
  #clientCabinet #cabinetBookingHistory .notice{padding:6px 8px;font-size:10px}
}
@media(prefers-reduced-motion:reduce){
  .wheel-wrap{filter:none}
}



/* ===== НОВЫЙ НЕОНОВЫЙ ОБРАЗ КОЛЕСА ===== */
#homeScreen h1{
  display:inline-block;
  padding:5px 15px 6px;
  margin:1px auto 2px;
  border:1px solid rgba(220,177,255,.72);
  border-radius:12px;
  color:#d9b8ff;
  background:linear-gradient(100deg,rgba(84,42,130,.18),rgba(28,30,75,.22));
  box-shadow:0 0 7px rgba(181,104,255,.48),0 0 16px rgba(132,91,255,.28),inset 0 0 10px rgba(194,142,255,.12);
  text-shadow:0 0 5px #d9b8ff,0 0 11px rgba(178,103,255,.95),0 0 22px rgba(132,91,255,.72);
}
#homeScreen .subtitle{width:min(94%,430px);margin:2px auto 3px}
#homeScreen .subtitle-prompt{
  color:#f0dfff;
  font-size:clamp(14px,3.8vw,18px);
  font-weight:700;
  line-height:1.24;
  text-shadow:0 0 6px rgba(255,255,255,.32),0 0 13px rgba(173,112,255,.55);
}

/* Двойной обод и тонкие световые точки по окружности */
#homeScreen .wheel-wrap{
  isolation:isolate;
  filter:drop-shadow(0 0 10px rgba(188,83,255,.68)) drop-shadow(0 0 23px rgba(102,105,255,.42)) drop-shadow(0 0 34px rgba(255,83,190,.2));
}
#homeScreen .wheel-frame{
  position:relative;
  z-index:1;
  border:6px solid transparent;
  border-radius:50%;
  padding:4px;
  outline:2px solid rgba(220,177,255,.82);
  outline-offset:3px;
  background:linear-gradient(#080510,#080510) padding-box,
    conic-gradient(from 0deg,#58aaff,#fa72d2,#a879ff,#d7a4ff,#58aaff) border-box;
  box-shadow:inset 0 0 0 2px rgba(230,197,255,.34),0 0 7px rgba(255,255,255,.62),
    0 0 13px rgba(194,92,255,.98),0 0 25px rgba(119,103,255,.78),0 0 39px rgba(255,93,196,.38),
    0 8px 24px rgba(0,0,0,.62);
}
#homeScreen .wheel-frame::before{
  content:"";
  position:absolute;
  inset:-11px;
  border:1px solid rgba(238,207,255,.72);
  border-radius:50%;
  box-shadow:0 0 7px rgba(255,255,255,.75),0 0 14px rgba(176,100,255,.72);
  pointer-events:none;
  z-index:3;
}
#homeScreen .wheel-frame::after{
  content:"";
  position:absolute;
  inset:-7px;
  border-radius:50%;
  pointer-events:none;
  z-index:4;
  background:
    radial-gradient(circle at 50% 0%,#fff 0 2px,transparent 3px),
    radial-gradient(circle at 75% 7%,#ffb9e8 0 2px,transparent 3px),
    radial-gradient(circle at 93% 25%,#b9dfff 0 2px,transparent 3px),
    radial-gradient(circle at 100% 50%,#fff 0 2px,transparent 3px),
    radial-gradient(circle at 93% 75%,#d6b8ff 0 2px,transparent 3px),
    radial-gradient(circle at 75% 93%,#fff 0 2px,transparent 3px),
    radial-gradient(circle at 50% 100%,#ffb9e8 0 2px,transparent 3px),
    radial-gradient(circle at 25% 93%,#b9dfff 0 2px,transparent 3px),
    radial-gradient(circle at 7% 75%,#fff 0 2px,transparent 3px),
    radial-gradient(circle at 0% 50%,#d6b8ff 0 2px,transparent 3px),
    radial-gradient(circle at 7% 25%,#fff 0 2px,transparent 3px),
    radial-gradient(circle at 25% 7%,#ffb9e8 0 2px,transparent 3px);
  filter:drop-shadow(0 0 4px #fff) drop-shadow(0 0 8px #c98bff);
}
#homeScreen #wheel{
  transform-origin:200px 200px;
  transform-box:view-box;
  transition:transform 9s cubic-bezier(.12,.72,.16,1);
  will-change:transform;
  backface-visibility:hidden;
}
#homeScreen #wheel .sector{
  stroke:rgba(255,224,255,.98);
  stroke-width:3.2;
  stroke-linejoin:round;
  paint-order:stroke fill;
  filter:drop-shadow(0 0 2px #fff) drop-shadow(0 0 5px rgba(255,120,225,.98))
    drop-shadow(0 0 10px rgba(142,112,255,.88));
}
#homeScreen #wheel .prize-label{
  fill:#fffaff;
  stroke:rgba(25,10,42,.94);
  stroke-width:1.8px;
  paint-order:stroke fill;
  filter:drop-shadow(0 0 4px rgba(255,255,255,.52)) drop-shadow(0 0 8px rgba(203,140,255,.72));
}
#homeScreen #wheel .center{
  stroke:#f0cfff;
  stroke-width:3.5;
  filter:drop-shadow(0 0 5px #fff) drop-shadow(0 0 11px #d58cff) drop-shadow(0 0 19px #8f7cff);
}
#homeScreen .pointer{
  border-top-color:#fff;
  filter:drop-shadow(0 0 3px #fff) drop-shadow(0 0 7px rgba(255,255,255,.95)) drop-shadow(0 0 13px rgba(230,220,255,.75));
}

/* Полупрозрачные розовые кнопки с мягкой неоновой окантовкой */
#homeScreen #spinButton,#homeScreen #openBookingButton,#homeScreen #shareButton{
  background:linear-gradient(105deg,rgba(255,133,204,.42),rgba(226,112,220,.38),rgba(184,137,255,.38));
  border:1.5px solid rgba(255,174,225,.92);
  color:#fffaff;
  box-shadow:0 0 6px rgba(255,130,210,.62),0 0 14px rgba(255,91,190,.42),
    0 0 22px rgba(169,107,255,.22),inset 0 1px 5px rgba(255,255,255,.3);
  backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px);
}
@media(max-height:740px){
 #homeScreen .wheel-wrap{width:min(76vw,33svh,330px)}
 #homeScreen .subtitle-prompt{font-size:clamp(12px,3.4vw,16px)}
}
@media(max-height:620px){
 #homeScreen .wheel-wrap{width:min(68vw,29svh,280px)}
 #homeScreen h1{font-size:15px;padding:3px 11px}
 #homeScreen .subtitle-prompt{font-size:11px}
}
@media(prefers-reduced-motion:reduce){
 #homeScreen #wheel{transition:none!important}
}



/* ===== ТОЧЕЧНЫЕ ИЗМЕНЕНИЯ КОЛЕСА: 3 СВЕТЛЫХ ОТТЕНКА, БИРЮЗОВЫЙ ЦЕНТР ===== */
#homeScreen #wheel .sector{
 stroke:rgba(238,220,255,.92)!important;
 stroke-width:2.1!important;
 filter:drop-shadow(0 0 2px rgba(190,157,235,.42))
        drop-shadow(0 0 4px rgba(239,177,215,.24))!important;
}
#homeScreen #wheel .center{
 fill:#20c8c2!important;
 stroke:#8cf5ed!important;
 stroke-width:3.5!important;
 filter:drop-shadow(0 0 3px rgba(32,220,211,.55))
        drop-shadow(0 0 7px rgba(32,220,211,.32))!important;
}
#homeScreen #wheel text:not(.prize-label){
 fill:#ffffff!important;
 stroke:rgba(255,255,255,.85)!important;
 stroke-width:.35px!important;
 paint-order:stroke fill!important;
 filter:drop-shadow(0 0 3px rgba(255,255,255,.95))
        drop-shadow(0 0 6px rgba(255,255,255,.62))!important;
}
#homeScreen .pointer{
 border-top-color:#c9a8f4!important;
 filter:drop-shadow(0 1px 2px rgba(0,0,0,.62))
        drop-shadow(0 0 2px rgba(188,151,232,.48))!important;
}



/* ===== V4: CYBER GLOW + ЧУТЬ СВЕТЛЕЕ ФОН + НОВОГОДНИЙ ДЕКОР ===== */
/* Cyber Glow: мягкие голубые, фиолетовые и розовые отблески */
#homeScreen #wheel .sector{
 stroke:rgba(225,235,255,.94)!important;
 stroke-width:2!important;
 filter:drop-shadow(0 0 2px rgba(131,201,232,.38))
        drop-shadow(0 0 3px rgba(180,154,239,.28))
        drop-shadow(0 0 4px rgba(230,154,203,.18))!important;
}
/* Центральная втулка — бирюзовая, сочетается с сиренево-розовой палитрой */
#homeScreen #wheel .center{
 fill:#32c9c2!important;
 stroke:#a0f4eb!important;
 stroke-width:3.5!important;
 filter:drop-shadow(0 0 3px rgba(50,201,194,.48))
        drop-shadow(0 0 6px rgba(50,201,194,.25))!important;
}
/* Фон остаётся неоновым, но становится немного светлее и мягче */
body{
 background:
  radial-gradient(ellipse at 50% 12%,rgba(112,72,160,.34) 0%,transparent 48%),
  radial-gradient(ellipse at 8% 78%,rgba(66,104,151,.19) 0%,transparent 42%),
  radial-gradient(ellipse at 92% 70%,rgba(170,82,151,.18) 0%,transparent 45%),
  linear-gradient(145deg,#10091d 0%,#1b1030 48%,#130c24 100%)!important;
}
/* Праздничные элементы плавают по экрану, не перекрывая управление */
.christmas-overlay{z-index:1!important}
.christmas-item{
 opacity:.72!important;
 text-shadow:0 0 6px rgba(255,255,255,.38);
 filter:
  drop-shadow(0 0 5px rgba(255,214,244,.68))
  drop-shadow(0 0 10px rgba(176,132,255,.52))
  drop-shadow(0 0 15px rgba(90,208,225,.28))!important;
}
.extra-candy-a{top:18%;left:34%;font-size:20px;animation-delay:.9s}
.extra-cane-a{top:38%;right:17%;font-size:23px;animation-delay:2.4s}
.extra-tree-a{top:66%;left:17%;font-size:22px;animation-delay:1.6s}
.extra-bauble-a{top:12%;right:38%;font-size:17px;animation-delay:2.8s}
.extra-bauble-b{top:47%;left:27%;font-size:17px;animation-delay:1.3s}
.extra-star-a{top:84%;left:43%;font-size:20px;animation-delay:3.1s}
.extra-gift-a{top:57%;right:24%;font-size:20px;animation-delay:.6s}
.extra-cane-b{top:28%;left:72%;font-size:21px;animation-delay:2.1s}
.extra-snow-a{top:90%;right:9%;font-size:19px;animation-delay:1.1s}
.extra-tree-b{top:76%;right:38%;font-size:22px;animation-delay:2.7s}
.extra-bauble-c{top:7%;left:65%;font-size:16px;animation-delay:1.8s}
.extra-star-b{top:63%;left:5%;font-size:19px;animation-delay:3.4s}



/* ===== DARK LUXURY VIOLET: единый стиль колеса ===== */
#homeScreen .wheel-wrap{
 filter:drop-shadow(0 8px 18px rgba(0,0,0,.52))
        drop-shadow(0 0 11px rgba(105,75,139,.18))!important;
}
#homeScreen .wheel-frame{
 border:5px solid transparent!important;
 padding:4px!important;
 background:
  linear-gradient(#100a18,#100a18) padding-box,
  conic-gradient(from 0deg,#39284b,#755c91,#49345f,#8b70a4,#39284b) border-box!important;
 box-shadow:
  0 0 0 2px rgba(12,7,19,.96),
  0 0 7px rgba(135,103,166,.38),
  0 0 17px rgba(92,64,124,.22),
  0 8px 24px rgba(0,0,0,.56)!important;
}
#homeScreen #wheel .sector{
 stroke:rgba(190,166,214,.48)!important;
 stroke-width:1.7!important;
 stroke-linejoin:round!important;
 paint-order:stroke fill!important;
 filter:drop-shadow(0 0 2px rgba(165,132,195,.20))!important;
}
#homeScreen #wheel .prize-label{
 fill:#f5effb!important;
 stroke:rgba(18,10,27,.88)!important;
 stroke-width:2px!important;
 paint-order:stroke fill!important;
 filter:drop-shadow(0 1px 2px rgba(0,0,0,.75))!important;
 font-weight:600!important;
}
#homeScreen #wheel .center{
 fill:#1b1127!important;
 stroke:#a58abb!important;
 stroke-width:3!important;
 filter:drop-shadow(0 0 3px rgba(165,138,187,.42))
        drop-shadow(0 0 8px rgba(116,82,145,.24))!important;
}
#homeScreen #wheel text:not(.prize-label){
 fill:#fffaff!important;
 stroke:none!important;
 filter:drop-shadow(0 0 3px rgba(225,210,241,.62))!important;
}
#homeScreen .pointer{
 border-top-color:#c5afd9!important;
 filter:drop-shadow(0 1px 2px rgba(0,0,0,.72))
        drop-shadow(0 0 4px rgba(173,143,199,.42))!important;
}



/* ===== Точечные правки главного экрана: заголовок, приветствие и гирлянда ===== */
#homeScreen h1{
  transform:translateY(-5px);
  margin:0 auto 1px;
}
#homeScreen .subtitle{
  display:flex;
  flex-direction:column;
  align-items:center;
  gap:6px;
  width:min(94%,430px);
  margin:1px auto 3px;
}
#homeScreen .subtitle-intro,
#homeScreen .subtitle-prompt{
  display:block;
  max-width:100%;
  margin:0;
  padding:0 5px;
  color:#e9ddf5;
  font-family:Georgia,"Times New Roman",serif;
  font-size:clamp(12px,3.25vw,15px);
  font-weight:400;
  font-style:normal;
  letter-spacing:.12px;
  line-height:1.3;
  text-shadow:0 0 6px rgba(173,112,255,.24);
}

/* Убираем красные и зелёные ёлочные шарики, оставляем остальной декор. */
.extra-bauble-a,.extra-bauble-c{display:none!important}

/* Гирлянда переливается разными праздничными цветами, независимо от палитры колеса. */
#homeScreen .garland{
  border-top-color:rgba(196,158,255,.72);
  filter:drop-shadow(0 0 4px rgba(174,123,255,.22));
}
#homeScreen .bulb{
  background:#ff4d5e;
  box-shadow:0 0 5px rgba(255,77,94,.85),0 0 12px rgba(255,77,94,.45);
  animation:treeLightCycle 2.8s ease-in-out infinite;
}
#homeScreen .bulb:nth-child(2){animation-delay:-.35s}
#homeScreen .bulb:nth-child(3){animation-delay:-.7s}
#homeScreen .bulb:nth-child(4){animation-delay:-1.05s}
#homeScreen .bulb:nth-child(5){animation-delay:-1.4s}
#homeScreen .bulb:nth-child(6){animation-delay:-1.75s}
#homeScreen .bulb:nth-child(7){animation-delay:-2.1s}
#homeScreen .bulb:nth-child(8){animation-delay:-2.45s}
#homeScreen .bulb:nth-child(9){animation-delay:-.9s}
#homeScreen .bulb:nth-child(10){animation-delay:-1.8s}
@keyframes treeLightCycle{
  0%,100%{background:#ff4d5e;box-shadow:0 0 5px rgba(255,77,94,.9),0 0 12px rgba(255,77,94,.48);opacity:.88;transform:scale(.94)}
  16%{background:#36df83;box-shadow:0 0 5px rgba(54,223,131,.95),0 0 13px rgba(54,223,131,.5);opacity:1;transform:scale(1.08)}
  33%{background:#4db8ff;box-shadow:0 0 5px rgba(77,184,255,.95),0 0 13px rgba(77,184,255,.5);opacity:.9;transform:scale(.96)}
  50%{background:#ffd34e;box-shadow:0 0 5px rgba(255,211,78,.95),0 0 13px rgba(255,211,78,.5);opacity:1;transform:scale(1.08)}
  66%{background:#ff8a36;box-shadow:0 0 5px rgba(255,138,54,.95),0 0 13px rgba(255,138,54,.5);opacity:.9;transform:scale(.96)}
  83%{background:#e77bff;box-shadow:0 0 5px rgba(231,123,255,.95),0 0 13px rgba(231,123,255,.5);opacity:1;transform:scale(1.08)}
}
@media(prefers-reduced-motion:reduce){#homeScreen .bulb{animation:none!important}}



/* ===== V8: НЕОНОВО-РОЗОВЫЙ ЦЕНТР КОЛЕСА ===== */
#homeScreen .wheel-frame svg > .center{
  fill:#ff3fae!important;
  stroke:#ffd0eb!important;
  stroke-width:3.5!important;
  filter:
    drop-shadow(0 0 3px rgba(255,255,255,.92))
    drop-shadow(0 0 7px rgba(255,63,174,.98))
    drop-shadow(0 0 15px rgba(255,35,153,.78))
    drop-shadow(0 0 23px rgba(220,65,190,.42))!important;
}
#homeScreen .wheel-frame svg > text{
  fill:#fffaff!important;
  stroke:none!important;
  filter:
    drop-shadow(0 0 2px #ffffff)
    drop-shadow(0 0 6px #ffb4df)
    drop-shadow(0 0 11px rgba(255,65,174,.95))!important;
}


/* ===== V9: ЛЕДЯНО-ГОЛУБОЕ НЕОНОВОЕ СВЕЧЕНИЕ ТЕКСТА ===== */
#homeScreen .subtitle-intro,
#homeScreen .subtitle-prompt{
  color:#d9f6ff!important;
  /* Georgia, размер, насыщенность и интервалы сохраняются из предыдущей версии. */
  text-shadow:
    0 0 2px rgba(255,255,255,.92),
    0 0 6px rgba(160,229,255,.82),
    0 0 12px rgba(74,190,255,.68),
    0 0 19px rgba(57,151,255,.34)!important;
}


/* ===== V10: РАВНОМЕРНОЕ ПЛАВАНИЕ ДЕКОРА ЗА КОЛЕСОМ ===== */
.christmas-overlay{
 position:fixed!important;
 inset:0!important;
 z-index:0!important;
 overflow:hidden!important;
 pointer-events:none!important;
}
.page{position:relative;z-index:1!important}
.christmas-item{
 position:absolute!important;
 right:auto!important;
 bottom:auto!important;
 opacity:.58!important;
 animation:christmasDriftSmooth 58s ease-in-out infinite alternate!important;
 will-change:transform,opacity;
}
.christmas-item:nth-child(1){top:5%;left:7%;--drift-x:8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-0.00s!important}
.christmas-item:nth-child(2){top:5%;left:32%;--drift-x:-7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-2.07s!important}
.christmas-item:nth-child(3){top:5%;left:61%;--drift-x:7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-4.14s!important}
.christmas-item:nth-child(4){top:5%;left:86%;--drift-x:-8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-6.21s!important}
.christmas-item:nth-child(5){top:19%;left:7%;--drift-x:-7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-8.28s!important}
.christmas-item:nth-child(6){top:19%;left:32%;--drift-x:7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-10.35s!important}
.christmas-item:nth-child(7){top:19%;left:61%;--drift-x:-8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-12.42s!important}
.christmas-item:nth-child(8){top:19%;left:86%;--drift-x:8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-14.49s!important}
.christmas-item:nth-child(9){top:33%;left:7%;--drift-x:7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-16.56s!important}
.christmas-item:nth-child(10){top:33%;left:32%;--drift-x:-8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-18.63s!important}
.christmas-item:nth-child(11){top:33%;left:61%;--drift-x:8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-20.70s!important}
.christmas-item:nth-child(12){top:33%;left:86%;--drift-x:-7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-22.77s!important}
.christmas-item:nth-child(13){top:47%;left:7%;--drift-x:-8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-24.84s!important}
.christmas-item:nth-child(14){top:47%;left:32%;--drift-x:8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-26.91s!important}
.christmas-item:nth-child(15){top:47%;left:61%;--drift-x:-7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-28.98s!important}
.christmas-item:nth-child(16){top:47%;left:86%;--drift-x:7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-31.05s!important}
.christmas-item:nth-child(17){top:61%;left:7%;--drift-x:8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-33.12s!important}
.christmas-item:nth-child(18){top:61%;left:32%;--drift-x:-7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-35.19s!important}
.christmas-item:nth-child(19){top:61%;left:61%;--drift-x:7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-37.26s!important}
.christmas-item:nth-child(20){top:61%;left:86%;--drift-x:-8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-39.33s!important}
.christmas-item:nth-child(21){top:75%;left:7%;--drift-x:-7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-41.40s!important}
.christmas-item:nth-child(22){top:75%;left:32%;--drift-x:7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-43.47s!important}
.christmas-item:nth-child(23){top:75%;left:61%;--drift-x:-8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-45.54s!important}
.christmas-item:nth-child(24){top:75%;left:86%;--drift-x:8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-47.61s!important}
.christmas-item:nth-child(25){top:89%;left:7%;--drift-x:7vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-49.68s!important}
.christmas-item:nth-child(26){top:89%;left:32%;--drift-x:-8vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-51.75s!important}
.christmas-item:nth-child(27){top:89%;left:61%;--drift-x:8vw;--drift-y:5vh;--drift-duration:58s;animation-delay:-53.82s!important}
.christmas-item:nth-child(28){top:89%;left:86%;--drift-x:-7vw;--drift-y:4vh;--drift-duration:58s;animation-delay:-55.89s!important}
@media(prefers-reduced-motion:reduce){.christmas-item{animation:none!important}}


/* ===== V11: НЕЖНАЯ ПОЛУПРОЗРАЧНАЯ ФИОЛЕТОВАЯ ПОДЛОЖКА ПОД ПРИВЕТСТВИЕМ ===== */
#homeScreen .subtitle{
  padding:7px 10px 8px!important;
  border:1px solid rgba(190,151,255,.22)!important;
  border-radius:13px!important;
  background:linear-gradient(
    135deg,
    rgba(104,62,151,.24),
    rgba(67,43,112,.19) 52%,
    rgba(91,58,139,.22)
  )!important;
  box-shadow:
    0 3px 14px rgba(8,3,20,.16),
    inset 0 0 12px rgba(194,157,255,.055)!important;
  -webkit-backdrop-filter:blur(5px);
  backdrop-filter:blur(5px);
}


/* ===== V12: ПОЛУПРОЗРАЧНОЕ КОЛЕСО — ПРАЗДНИЧНЫЙ ДЕКОР ВИДЕН СКВОЗЬ НЕГО ===== */
#homeScreen .wheel-frame{
  background:
    linear-gradient(rgba(16,10,24,.38),rgba(16,10,24,.38)) padding-box,
    conic-gradient(from 0deg,#39284b,#755c91,#49345f,#8b70a4,#39284b) border-box!important;
  -webkit-backdrop-filter:blur(1.5px);
  backdrop-filter:blur(1.5px);
}
#homeScreen #wheel .sector{
  fill-opacity:.76!important;
}
#homeScreen #wheel .center{
  fill-opacity:.88!important;
}
/* Подписи и указатель остаются чёткими поверх прозрачных секторов. */
#homeScreen #wheel .prize-label{
  opacity:1!important;
}
#homeScreen .pointer{
  opacity:.94!important;
}



/* ===== V13: ПРАЗДНИЧНЫЙ ФИНАЛЬНЫЙ ШТРИХ ===== */
/* Приветственные строки без панели: меньше размер и мягкий ледяной оттенок. */
#homeScreen .subtitle{
  background:transparent!important;
  border:0!important;
  box-shadow:none!important;
  backdrop-filter:none!important;
  padding:0!important;
  gap:4px!important;
}
#homeScreen .subtitle-intro,
#homeScreen .subtitle-prompt{
  background:transparent!important;
  border:0!important;
  box-shadow:none!important;
  color:#dff7ff!important;
  font-size:clamp(11px,2.9vw,13px)!important;
  font-weight:400!important;
  text-shadow:0 0 2px rgba(255,255,255,.72),0 0 5px rgba(164,226,255,.52),0 0 9px rgba(87,178,255,.28)!important;
}
/* Лавандовый центр колеса и спокойное свечение звезды. */
#homeScreen .wheel-frame svg > .center{
  fill:#b99be8!important;
  stroke:#e3d4ff!important;
  stroke-width:3.2!important;
  filter:drop-shadow(0 0 3px rgba(225,207,255,.78)) drop-shadow(0 0 8px rgba(174,139,226,.58))!important;
}
#homeScreen .wheel-frame svg > text{
  fill:#fffaff!important;
  stroke:none!important;
  filter:drop-shadow(0 0 2px #fff) drop-shadow(0 0 5px rgba(219,201,255,.72))!important;
}
/* Полное вращение 15 секунд с плавным ускорением и длинным мягким торможением. */
#homeScreen #wheel{
  transition:transform 12s cubic-bezier(.10,.72,.12,1)!important;
  will-change:transform;
}
@media(prefers-reduced-motion:reduce){#homeScreen #wheel{transition:transform 15s cubic-bezier(.10,.72,.12,1)!important}}
/* Хаотичное, но равномерное плавание каждого элемента по всему экрану. */
.christmas-overlay{z-index:0!important;pointer-events:none!important}
.christmas-item{
  animation:decorChaos var(--chaos-duration,49s) ease-in-out infinite alternate!important;
  animation-delay:var(--chaos-delay,0s)!important;
  will-change:transform;
}
@keyframes decorChaos{
  0%{transform:translate3d(0,0,0) rotate(-13deg) scale(.92)}
  23%{transform:translate3d(var(--chaos-x,18vw),calc(var(--chaos-y,20vh)*-.55),0) rotate(10deg) scale(1.05)}
  51%{transform:translate3d(calc(var(--chaos-x,18vw)*-.72),var(--chaos-y,20vh),0) rotate(-8deg) scale(.97)}
  76%{transform:translate3d(calc(var(--chaos-x,18vw)*.55),calc(var(--chaos-y,20vh)*-.8),0) rotate(14deg) scale(1.04)}
  100%{transform:translate3d(calc(var(--chaos-x,18vw)*-.45),calc(var(--chaos-y,20vh)*.65),0) rotate(-11deg) scale(.94)}
}
.christmas-item:nth-child(1){--chaos-x:19vw;--chaos-y:17vh;--chaos-duration:47s;--chaos-delay:-8s}
.christmas-item:nth-child(2){--chaos-x:-22vw;--chaos-y:21vh;--chaos-duration:55s;--chaos-delay:-21s}
.christmas-item:nth-child(3){--chaos-x:25vw;--chaos-y:-19vh;--chaos-duration:51s;--chaos-delay:-13s}
.christmas-item:nth-child(4){--chaos-x:-17vw;--chaos-y:-24vh;--chaos-duration:59s;--chaos-delay:-31s}
.christmas-item:nth-child(5){--chaos-x:21vw;--chaos-y:23vh;--chaos-duration:46s;--chaos-delay:-17s}
.christmas-item:nth-child(6){--chaos-x:-24vw;--chaos-y:16vh;--chaos-duration:57s;--chaos-delay:-6s}
.christmas-item:nth-child(7){--chaos-x:16vw;--chaos-y:-22vh;--chaos-duration:52s;--chaos-delay:-26s}
.christmas-item:nth-child(8){--chaos-x:-20vw;--chaos-y:19vh;--chaos-duration:61s;--chaos-delay:-38s}
.christmas-item:nth-child(9){--chaos-x:23vw;--chaos-y:22vh;--chaos-duration:48s;--chaos-delay:-11s}
.christmas-item:nth-child(10){--chaos-x:-18vw;--chaos-y:-18vh;--chaos-duration:56s;--chaos-delay:-29s}
.christmas-item:nth-child(11){--chaos-x:20vw;--chaos-y:24vh;--chaos-duration:50s;--chaos-delay:-19s}
.christmas-item:nth-child(12){--chaos-x:-25vw;--chaos-y:20vh;--chaos-duration:60s;--chaos-delay:-42s}
.christmas-item:nth-child(13){--chaos-x:17vw;--chaos-y:-23vh;--chaos-duration:45s;--chaos-delay:-15s}
.christmas-item:nth-child(14){--chaos-x:-21vw;--chaos-y:18vh;--chaos-duration:58s;--chaos-delay:-34s}
.christmas-item:nth-child(15){--chaos-x:24vw;--chaos-y:17vh;--chaos-duration:53s;--chaos-delay:-23s}
.christmas-item:nth-child(16){--chaos-x:-16vw;--chaos-y:-21vh;--chaos-duration:62s;--chaos-delay:-4s}
.christmas-item:nth-child(17){--chaos-x:22vw;--chaos-y:20vh;--chaos-duration:49s;--chaos-delay:-37s}
.christmas-item:nth-child(18){--chaos-x:-23vw;--chaos-y:22vh;--chaos-duration:57s;--chaos-delay:-18s}
.christmas-item:nth-child(19){--chaos-x:18vw;--chaos-y:-19vh;--chaos-duration:46s;--chaos-delay:-27s}
.christmas-item:nth-child(20){--chaos-x:-19vw;--chaos-y:23vh;--chaos-duration:54s;--chaos-delay:-9s}
.christmas-item:nth-child(21){--chaos-x:25vw;--chaos-y:-20vh;--chaos-duration:60s;--chaos-delay:-33s}
/* Новогодняя шапка и конфетти поверх выигрышного окна. */
.new-year-greeting{
  margin:0 0 10px;
  color:#e7d8ff;
  font-family:Georgia,"Times New Roman",serif;
  font-size:clamp(19px,5.3vw,23px);
  font-weight:400;
  letter-spacing:.35px;
  text-shadow:0 0 3px rgba(255,255,255,.72),0 0 9px rgba(185,151,255,.75),0 0 16px rgba(113,153,255,.35);
}
#celebration{z-index:45!important;pointer-events:none!important}
#celebration .confetti{z-index:46!important}
.overlay{z-index:30!important}
.modal{position:relative;z-index:31!important}

/* ===== V14: УВЕЛИЧЕННОЕ ВРЕМЯ СООБЩЕНИЙ И НОВОГОДНЯЯ ШАПКА ===== */
#homeScreen #wheel{
  transition:transform 12s cubic-bezier(.10,.72,.12,1)!important;
}
@media(prefers-reduced-motion:reduce){
  #homeScreen #wheel{transition:transform 30s cubic-bezier(.10,.72,.12,1)!important}
}
.overlay{
  flex-direction:column!important;
  justify-content:center!important;
  gap:10px!important;
}
.overlay .new-year-greeting{
  width:min(100%,340px);
  margin:0!important;
  text-align:center;
}
.overlay .modal{
  padding-top:17px!important;
}

/* V22 — Неоновая волна и страница информации */
.bottom-nav{
 position:fixed;isolation:isolate;grid-template-columns:repeat(4,minmax(0,1fr));
 padding:7px 10px calc(7px + env(safe-area-inset-bottom));
 background:rgba(7,4,16,.97);border-top:1px solid rgba(169,112,255,.48);
 box-shadow:0 -5px 25px rgba(108,69,255,.2);
}
.bottom-nav .nav-wave-indicator{
 position:absolute;z-index:0;left:10px;top:7px;bottom:calc(7px + env(safe-area-inset-bottom));
 width:calc((100% - 20px)/4);border-radius:15px;overflow:hidden;pointer-events:none;
 background:linear-gradient(145deg,rgba(18,12,35,.98),rgba(36,18,64,.96));
 border:1px solid rgba(174,112,255,.58);
 box-shadow:inset 0 0 15px rgba(122,70,255,.22),0 0 14px rgba(132,75,255,.25);
 transform:translateX(0);transition:transform .58s cubic-bezier(.22,.85,.25,1);
}
.nav-wave-indicator span{
 position:absolute;inset:-60% -35%;
 background:linear-gradient(105deg,transparent 35%,rgba(180,111,255,.04) 43%,rgba(192,127,255,.3) 50%,rgba(100,155,255,.16) 56%,transparent 65%);
 transform:translateX(-65%) skewX(-18deg);animation:navNeonWave 3.2s ease-in-out infinite;
}
@keyframes navNeonWave{0%,100%{transform:translateX(-65%) skewX(-18deg);opacity:.45}50%{transform:translateX(65%) skewX(-18deg);opacity:1}}
.bottom-nav button{position:relative;z-index:1;min-width:0;min-height:52px;padding:5px 1px;background:transparent!important;border:0!important;box-shadow:none!important;border-radius:12px;color:#c5b4db;font-size:clamp(9px,2.7vw,11px);gap:3px;transition:color .35s ease,transform .35s ease;text-shadow:none}
.bottom-nav button .nav-icon{width:26px;height:26px;color:#bd91ed;filter:drop-shadow(0 0 4px rgba(188,104,255,.35));transition:color .35s ease,filter .35s ease,transform .35s ease}
.bottom-nav button.active{color:#fff0ff;background:transparent!important;text-shadow:0 0 9px rgba(205,125,255,.55);transform:translateY(-1px)}
.bottom-nav button.active .nav-icon{color:#f0c5ff;filter:drop-shadow(0 0 7px #d65cff) drop-shadow(0 0 13px #4c9dff);transform:scale(1.06)}
/* Price List inside Information */
.price-list-entry{display:block;width:100%;margin:0 0 18px;padding:0;border:1px solid rgba(174,125,230,.38);border-radius:16px;overflow:hidden;background:linear-gradient(120deg,rgba(55,34,78,.58),rgba(18,12,30,.88));box-shadow:0 6px 20px rgba(0,0,0,.24);cursor:zoom-in}
.price-list-entry img{display:block;width:100%;height:auto;max-height:none;object-fit:contain}
.price-list-entry:active{transform:scale(.99)}
.price-list-caption{display:block;padding:11px 14px;color:#eadcf7;font-size:12px;letter-spacing:2px;text-align:center}
#priceListViewer{display:none;position:fixed;inset:0;z-index:1000;background:rgba(0,0,0,.96);align-items:center;justify-content:center;padding:env(safe-area-inset-top) 8px env(safe-area-inset-bottom)}
#priceListViewer.open{display:flex}
#priceListViewer img{display:block;max-width:100%;max-height:100%;width:auto;height:auto;object-fit:contain;touch-action:pinch-zoom}
#priceListViewerClose{position:absolute;top:calc(12px + env(safe-area-inset-top));right:14px;width:42px;height:42px;border:1px solid rgba(220,190,255,.5);border-radius:50%;background:rgba(25,15,35,.9);color:#fff;font-size:28px;line-height:1;z-index:2}
#informationSection{
 display:none;position:fixed;inset:0;z-index:8;width:100%;height:100dvh;overflow-y:auto;overflow-x:hidden;
 padding:calc(20px + env(safe-area-inset-top)) 16px calc(86px + env(safe-area-inset-bottom));
 background:radial-gradient(ellipse at 50% 8%,rgba(108,60,160,.28),transparent 48%),linear-gradient(160deg,#10091d,#080611 75%);color:#fff;
}
.information-inner{width:100%;max-width:440px;margin:0 auto;text-align:center}
.information-eyebrow{color:#c79aff;font-size:10px;letter-spacing:4px;margin:8px 0}
.information-inner h2{color:#f1ddff;font:400 25px Georgia,serif;text-shadow:0 0 12px rgba(185,120,255,.4);margin:10px 0}
.information-intro{color:#c9b8d9;font-size:12px;line-height:1.5;margin:8px 0 20px}
.information-list{display:flex;flex-direction:column;gap:10px}
.information-item{display:flex;align-items:center;gap:13px;min-height:62px;padding:11px 14px;text-align:left;text-decoration:none;color:#f5eaff;border:1px solid rgba(174,125,230,.34);border-radius:15px;background:linear-gradient(120deg,rgba(55,34,78,.72),rgba(18,12,30,.88));box-shadow:inset 0 0 16px rgba(145,90,220,.07),0 5px 16px rgba(0,0,0,.18);transition:border-color .25s ease,transform .25s ease}
.information-item:active{transform:scale(.985);border-color:rgba(210,160,255,.75)}
.information-icon{width:34px;height:34px;flex:0 0 34px;display:grid;place-items:center;border-radius:11px;background:rgba(157,100,220,.17);color:#e2c2ff;font-size:19px;text-shadow:0 0 9px rgba(185,120,255,.55)}
.information-item>span:nth-child(2){display:flex;flex-direction:column;gap:4px;min-width:0;flex:1}
.information-item small{color:#bda8d0;font-size:10px;letter-spacing:.5px}
.information-item strong{color:#f4e8ff;font-size:13px;font-weight:500;overflow-wrap:anywhere}
.information-arrow{color:#c99aff;display:grid;place-items:center;flex:0 0 20px}.external-link-svg{display:block;width:17px;height:17px;flex:none}.information-icon svg{display:block}
.information-static{cursor:default}
.information-footer{color:#8f7aa5;font-size:9px;letter-spacing:2px;margin:24px 0 8px}
@media(prefers-reduced-motion:reduce){.bottom-nav .nav-wave-indicator,.nav-wave-indicator span,.bottom-nav button{transition:none!important;animation:none!important}}

/* Mobile performance: preserve the festive decor without expensive layered filters. */
@media(max-width:600px){
 .christmas-item{filter:none!important;animation-duration:7s!important;text-shadow:0 0 5px rgba(175,125,255,.35)}
 .christmas-item.extra-candy-a,.christmas-item.extra-cane-a,.christmas-item.extra-tree-a,.christmas-item.extra-star-a,.christmas-item.extra-gift-a,.christmas-item.extra-cane-b,.christmas-item.extra-snow-a,.christmas-item.extra-tree-b,.christmas-item.extra-star-b{display:none!important}
 .wheel-wrap,.wheel-frame,#wheel .sector,#wheel .prize-label{filter:none!important}
}

/* ===== V30: спокойное движение декора и доработка информации ===== */
.christmas-item{
  animation-name:christmasSlowFloat !important;
  animation-duration:180s !important;
  animation-timing-function:ease-in-out !important;
  animation-iteration-count:infinite !important;
  animation-direction:alternate !important;
}
@keyframes christmasSlowFloat{
  0%{transform:translate3d(0,0,0) rotate(-3deg)}
  25%{transform:translate3d(22vw,18vh,0) rotate(1deg)}
  50%{transform:translate3d(-18vw,34vh,0) rotate(3deg)}
  75%{transform:translate3d(28vw,-16vh,0) rotate(-1deg)}
  100%{transform:translate3d(-8vw,-25vh,0) rotate(-3deg)}
}
.price-list-entry{margin-bottom:4px!important}
.price-list-caption{
  padding:7px 10px!important;
  font-size:9px!important;
  letter-spacing:1.2px!important;
}
.price-scroll-hint{
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  gap:2px;
  margin:2px auto 12px;
  color:#c9a7f2;
  font-size:8px;
  letter-spacing:2px;
  opacity:.82;
  animation:priceHintPulse 2.8s ease-in-out infinite;
}
.price-scroll-hint svg{display:block}
@keyframes priceHintPulse{
  0%,100%{transform:translateY(0);opacity:.55}
  50%{transform:translateY(4px);opacity:1}
}
.information-icon svg{width:19px;height:19px}


/* Иконка и подпись кнопки «Поделиться» — единая центрированная группа */
#homeScreen #shareButton{
 display:flex;
 position:relative;
 align-items:center;
 justify-content:center;
 gap:9px;
}
#homeScreen #shareButton .external-link-svg{
 display:block;
 position:absolute;
 right:18px;
 flex:0 0 17px;
 margin:0;
}


/* ===== V35: независимое хаотичное движение каждого украшения ===== */
.christmas-overlay{
  z-index:0 !important;
  overflow:hidden;
}
.christmas-item{
  animation-name:christmasWander !important;
  animation-duration:var(--drift-duration,48s) !important;
  animation-delay:var(--drift-delay,-7s) !important;
  animation-timing-function:ease-in-out !important;
  animation-iteration-count:infinite !important;
  animation-direction:alternate !important;
  transform-origin:center;
  will-change:transform;
}
/* Для первых 36 украшений задаём разные направления и фазы. */
.christmas-item:nth-child(19){--drift-x:18vw;--drift-y:13vh;--drift-duration:53s;--drift-delay:-17s}
.christmas-item:nth-child(20){--drift-x:-16vw;--drift-y:19vh;--drift-duration:61s;--drift-delay:-29s}
.christmas-item:nth-child(21){--drift-x:12vw;--drift-y:-17vh;--drift-duration:47s;--drift-delay:-11s}
.christmas-item:nth-child(22){--drift-x:-21vw;--drift-y:-12vh;--drift-duration:66s;--drift-delay:-38s}
.christmas-item:nth-child(23){--drift-x:24vw;--drift-y:8vh;--drift-duration:57s;--drift-delay:-22s}
.christmas-item:nth-child(24){--drift-x:-12vw;--drift-y:22vh;--drift-duration:71s;--drift-delay:-44s}
.christmas-item:nth-child(25){--drift-x:20vw;--drift-y:-19vh;--drift-duration:49s;--drift-delay:-31s}
.christmas-item:nth-child(26){--drift-x:-24vw;--drift-y:15vh;--drift-duration:63s;--drift-delay:-13s}
.christmas-item:nth-child(27){--drift-x:15vw;--drift-y:24vh;--drift-duration:55s;--drift-delay:-41s}
.christmas-item:nth-child(28){--drift-x:-18vw;--drift-y:-21vh;--drift-duration:68s;--drift-delay:-19s}
.christmas-item:nth-child(29){--drift-x:23vw;--drift-y:-9vh;--drift-duration:51s;--drift-delay:-35s}
.christmas-item:nth-child(30){--drift-x:-13vw;--drift-y:17vh;--drift-duration:73s;--drift-delay:-25s}
.christmas-item:nth-child(31){--drift-x:17vw;--drift-y:-23vh;--drift-duration:59s;--drift-delay:-48s}
.christmas-item:nth-child(32){--drift-x:-22vw;--drift-y:11vh;--drift-duration:64s;--drift-delay:-8s}
.christmas-item:nth-child(33){--drift-x:11vw;--drift-y:20vh;--drift-duration:46s;--drift-delay:-33s}
.christmas-item:nth-child(34){--drift-x:-19vw;--drift-y:-16vh;--drift-duration:70s;--drift-delay:-15s}
.christmas-item:nth-child(35){--drift-x:21vw;--drift-y:16vh;--drift-duration:56s;--drift-delay:-52s}
.christmas-item:nth-child(36){--drift-x:-15vw;--drift-y:-20vh;--drift-duration:62s;--drift-delay:-27s}
@keyframes christmasWander{
  0%{transform:translate3d(0,0,0) rotate(-12deg) scale(.96)}
  22%{transform:translate3d(calc(var(--drift-x,18vw)*.55),calc(var(--drift-y,16vh)*-.35),0) rotate(9deg) scale(1.04)}
  48%{transform:translate3d(calc(var(--drift-x,18vw)*-.28),calc(var(--drift-y,16vh)*.72),0) rotate(-8deg) scale(.98)}
  73%{transform:translate3d(calc(var(--drift-x,18vw)*.82),calc(var(--drift-y,16vh)*.38),0) rotate(13deg) scale(1.03)}
  100%{transform:translate3d(var(--drift-x,18vw),var(--drift-y,16vh),0) rotate(-10deg) scale(.97)}
}
@media(prefers-reduced-motion:reduce){.christmas-item{animation:none!important}}

/* ===== V36: 57 украшений, хаотичное плавание по всему фону =====
   Индивидуальные позиции, траектории, скорость и мягкое свечение. */
.christmas-overlay{z-index:0!important;overflow:hidden!important;pointer-events:none!important}
.christmas-item{
 position:absolute!important;
 opacity:.76!important;
 filter:drop-shadow(0 0 4px rgba(255,220,255,.92))
        drop-shadow(0 0 9px rgba(190,130,255,.82))
        drop-shadow(0 0 15px rgba(255,120,210,.48))!important;
 animation:holidayWanderV36 var(--v36-duration,58s) ease-in-out infinite alternate!important;
 animation-delay:var(--v36-delay,-11s)!important;
 will-change:transform,opacity;
 transform-origin:center;
}
@keyframes holidayWanderV36{
 0%{transform:translate3d(0,0,0) rotate(-13deg) scale(.92);opacity:.58}
 23%{transform:translate3d(var(--v36-x,13vw),var(--v36-y,9vh),0) rotate(8deg) scale(1.05);opacity:.88}
 51%{transform:translate3d(calc(var(--v36-x)*-.72),calc(var(--v36-y)*.68),0) rotate(-9deg) scale(.98);opacity:.68}
 77%{transform:translate3d(calc(var(--v36-x)*.54),calc(var(--v36-y)*-.82),0) rotate(12deg) scale(1.04);opacity:.92}
 100%{transform:translate3d(calc(var(--v36-x)*-.35),calc(var(--v36-y)*-.42),0) rotate(-7deg) scale(.95);opacity:.64}
}
.christmas-overlay .christmas-item:nth-child(1){top:22.0%!important;left:14.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:-14vw;--v36-y:-12vh;--v36-duration:47s;--v36-delay:0s}
.christmas-overlay .christmas-item:nth-child(2){top:75.0%!important;left:51.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:3vw;--v36-y:11vh;--v36-duration:58s;--v36-delay:-17s}
.christmas-overlay .christmas-item:nth-child(3){top:35.0%!important;left:88.0%!important;right:auto!important;bottom:auto!important;font-size:18px!important;--v36-x:-9vw;--v36-y:9vh;--v36-duration:69s;--v36-delay:-34s}
.christmas-overlay .christmas-item:nth-child(4){top:88.0%!important;left:28.0%!important;right:auto!important;bottom:auto!important;font-size:25px!important;--v36-x:8vw;--v36-y:7vh;--v36-duration:80s;--v36-delay:-51s}
.christmas-overlay .christmas-item:nth-child(5){top:48.0%!important;left:65.0%!important;right:auto!important;bottom:auto!important;font-size:21px!important;--v36-x:-4vw;--v36-y:5vh;--v36-duration:57s;--v36-delay:-68s}
.christmas-overlay .christmas-item:nth-child(6){top:8.0%!important;left:5.0%!important;right:auto!important;bottom:auto!important;font-size:17px!important;--v36-x:13vw;--v36-y:3vh;--v36-duration:68s;--v36-delay:-6s}
.christmas-overlay .christmas-item:nth-child(7){top:61.0%!important;left:42.0%!important;right:auto!important;bottom:auto!important;font-size:24px!important;--v36-x:1vw;--v36-y:1vh;--v36-duration:79s;--v36-delay:-23s}
.christmas-overlay .christmas-item:nth-child(8){top:21.0%!important;left:79.0%!important;right:auto!important;bottom:auto!important;font-size:20px!important;--v36-x:-11vw;--v36-y:-1vh;--v36-duration:56s;--v36-delay:-40s}
.christmas-overlay .christmas-item:nth-child(9){top:74.0%!important;left:19.0%!important;right:auto!important;bottom:auto!important;font-size:16px!important;--v36-x:6vw;--v36-y:-3vh;--v36-duration:67s;--v36-delay:-57s}
.christmas-overlay .christmas-item:nth-child(10){top:34.0%!important;left:56.0%!important;right:auto!important;bottom:auto!important;font-size:23px!important;--v36-x:-6vw;--v36-y:-5vh;--v36-duration:78s;--v36-delay:-74s}
.christmas-overlay .christmas-item:nth-child(11){top:87.0%!important;left:93.0%!important;right:auto!important;bottom:auto!important;font-size:19px!important;--v36-x:11vw;--v36-y:-7vh;--v36-duration:55s;--v36-delay:-12s}
.christmas-overlay .christmas-item:nth-child(12){top:47.0%!important;left:33.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:-1vw;--v36-y:-9vh;--v36-duration:66s;--v36-delay:-29s}
.christmas-overlay .christmas-item:nth-child(13){top:7.0%!important;left:70.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:-13vw;--v36-y:-11vh;--v36-duration:77s;--v36-delay:-46s}
.christmas-overlay .christmas-item:nth-child(14){top:60.0%!important;left:10.0%!important;right:auto!important;bottom:auto!important;font-size:18px!important;--v36-x:4vw;--v36-y:12vh;--v36-duration:54s;--v36-delay:-63s}
.christmas-overlay .christmas-item:nth-child(15){top:20.0%!important;left:47.0%!important;right:auto!important;bottom:auto!important;font-size:25px!important;--v36-x:-8vw;--v36-y:10vh;--v36-duration:65s;--v36-delay:-1s}
.christmas-overlay .christmas-item:nth-child(16){top:73.0%!important;left:84.0%!important;right:auto!important;bottom:auto!important;font-size:21px!important;--v36-x:9vw;--v36-y:8vh;--v36-duration:76s;--v36-delay:-18s}
.christmas-overlay .christmas-item:nth-child(17){top:33.0%!important;left:24.0%!important;right:auto!important;bottom:auto!important;font-size:17px!important;--v36-x:-3vw;--v36-y:6vh;--v36-duration:53s;--v36-delay:-35s}
.christmas-overlay .christmas-item:nth-child(18){top:86.0%!important;left:61.0%!important;right:auto!important;bottom:auto!important;font-size:24px!important;--v36-x:14vw;--v36-y:4vh;--v36-duration:64s;--v36-delay:-52s}
.christmas-overlay .christmas-item:nth-child(19){top:46.0%!important;left:1.0%!important;right:auto!important;bottom:auto!important;font-size:20px!important;--v36-x:2vw;--v36-y:2vh;--v36-duration:75s;--v36-delay:-69s}
.christmas-overlay .christmas-item:nth-child(20){top:6.0%!important;left:38.0%!important;right:auto!important;bottom:auto!important;font-size:16px!important;--v36-x:-10vw;--v36-y:-8vh;--v36-duration:52s;--v36-delay:-7s}
.christmas-overlay .christmas-item:nth-child(21){top:59.0%!important;left:75.0%!important;right:auto!important;bottom:auto!important;font-size:23px!important;--v36-x:7vw;--v36-y:-2vh;--v36-duration:63s;--v36-delay:-24s}
.christmas-overlay .christmas-item:nth-child(22){top:19.0%!important;left:15.0%!important;right:auto!important;bottom:auto!important;font-size:19px!important;--v36-x:-5vw;--v36-y:-4vh;--v36-duration:74s;--v36-delay:-41s}
.christmas-overlay .christmas-item:nth-child(23){top:72.0%!important;left:52.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:12vw;--v36-y:-6vh;--v36-duration:51s;--v36-delay:-58s}
.christmas-overlay .christmas-item:nth-child(24){top:32.0%!important;left:89.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:9vw;--v36-y:-8vh;--v36-duration:62s;--v36-delay:-75s}
.christmas-overlay .christmas-item:nth-child(25){top:85.0%!important;left:29.0%!important;right:auto!important;bottom:auto!important;font-size:18px!important;--v36-x:-12vw;--v36-y:-10vh;--v36-duration:73s;--v36-delay:-13s}
.christmas-overlay .christmas-item:nth-child(26){top:45.0%!important;left:66.0%!important;right:auto!important;bottom:auto!important;font-size:25px!important;--v36-x:5vw;--v36-y:-12vh;--v36-duration:50s;--v36-delay:-30s}
.christmas-overlay .christmas-item:nth-child(27){top:5.0%!important;left:6.0%!important;right:auto!important;bottom:auto!important;font-size:21px!important;--v36-x:-7vw;--v36-y:11vh;--v36-duration:61s;--v36-delay:-47s}
.christmas-overlay .christmas-item:nth-child(28){top:58.0%!important;left:43.0%!important;right:auto!important;bottom:auto!important;font-size:17px!important;--v36-x:10vw;--v36-y:9vh;--v36-duration:72s;--v36-delay:-64s}
.christmas-overlay .christmas-item:nth-child(29){top:18.0%!important;left:80.0%!important;right:auto!important;bottom:auto!important;font-size:24px!important;--v36-x:-2vw;--v36-y:7vh;--v36-duration:49s;--v36-delay:-2s}
.christmas-overlay .christmas-item:nth-child(30){top:71.0%!important;left:20.0%!important;right:auto!important;bottom:auto!important;font-size:20px!important;--v36-x:-14vw;--v36-y:5vh;--v36-duration:60s;--v36-delay:-19s}
.christmas-overlay .christmas-item:nth-child(31){top:31.0%!important;left:57.0%!important;right:auto!important;bottom:auto!important;font-size:16px!important;--v36-x:3vw;--v36-y:3vh;--v36-duration:71s;--v36-delay:-36s}
.christmas-overlay .christmas-item:nth-child(32){top:84.0%!important;left:94.0%!important;right:auto!important;bottom:auto!important;font-size:23px!important;--v36-x:-9vw;--v36-y:1vh;--v36-duration:48s;--v36-delay:-53s}
.christmas-overlay .christmas-item:nth-child(33){top:44.0%!important;left:34.0%!important;right:auto!important;bottom:auto!important;font-size:19px!important;--v36-x:8vw;--v36-y:-1vh;--v36-duration:59s;--v36-delay:-70s}
.christmas-overlay .christmas-item:nth-child(34){top:4.0%!important;left:71.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:-4vw;--v36-y:-3vh;--v36-duration:70s;--v36-delay:-8s}
.christmas-overlay .christmas-item:nth-child(35){top:57.0%!important;left:11.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:13vw;--v36-y:-5vh;--v36-duration:47s;--v36-delay:-25s}
.christmas-overlay .christmas-item:nth-child(36){top:17.0%!important;left:48.0%!important;right:auto!important;bottom:auto!important;font-size:18px!important;--v36-x:1vw;--v36-y:-7vh;--v36-duration:58s;--v36-delay:-42s}
.christmas-overlay .christmas-item:nth-child(37){top:70.0%!important;left:85.0%!important;right:auto!important;bottom:auto!important;font-size:25px!important;--v36-x:-11vw;--v36-y:-9vh;--v36-duration:69s;--v36-delay:-59s}
.christmas-overlay .christmas-item:nth-child(38){top:30.0%!important;left:25.0%!important;right:auto!important;bottom:auto!important;font-size:21px!important;--v36-x:6vw;--v36-y:-11vh;--v36-duration:80s;--v36-delay:-76s}
.christmas-overlay .christmas-item:nth-child(39){top:83.0%!important;left:62.0%!important;right:auto!important;bottom:auto!important;font-size:17px!important;--v36-x:-6vw;--v36-y:12vh;--v36-duration:57s;--v36-delay:-14s}
.christmas-overlay .christmas-item:nth-child(40){top:43.0%!important;left:2.0%!important;right:auto!important;bottom:auto!important;font-size:24px!important;--v36-x:11vw;--v36-y:10vh;--v36-duration:68s;--v36-delay:-31s}
.christmas-overlay .christmas-item:nth-child(41){top:3.0%!important;left:39.0%!important;right:auto!important;bottom:auto!important;font-size:20px!important;--v36-x:-1vw;--v36-y:8vh;--v36-duration:79s;--v36-delay:-48s}
.christmas-overlay .christmas-item:nth-child(42){top:56.0%!important;left:76.0%!important;right:auto!important;bottom:auto!important;font-size:16px!important;--v36-x:-13vw;--v36-y:6vh;--v36-duration:56s;--v36-delay:-65s}
.christmas-overlay .christmas-item:nth-child(43){top:16.0%!important;left:16.0%!important;right:auto!important;bottom:auto!important;font-size:23px!important;--v36-x:4vw;--v36-y:4vh;--v36-duration:67s;--v36-delay:-3s}
.christmas-overlay .christmas-item:nth-child(44){top:69.0%!important;left:53.0%!important;right:auto!important;bottom:auto!important;font-size:19px!important;--v36-x:-8vw;--v36-y:2vh;--v36-duration:78s;--v36-delay:-20s}
.christmas-overlay .christmas-item:nth-child(45){top:29.0%!important;left:90.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:9vw;--v36-y:-8vh;--v36-duration:55s;--v36-delay:-37s}
.christmas-overlay .christmas-item:nth-child(46){top:82.0%!important;left:30.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:-3vw;--v36-y:-2vh;--v36-duration:66s;--v36-delay:-54s}
.christmas-overlay .christmas-item:nth-child(47){top:42.0%!important;left:67.0%!important;right:auto!important;bottom:auto!important;font-size:18px!important;--v36-x:14vw;--v36-y:-4vh;--v36-duration:77s;--v36-delay:-71s}
.christmas-overlay .christmas-item:nth-child(48){top:95.0%!important;left:7.0%!important;right:auto!important;bottom:auto!important;font-size:25px!important;--v36-x:2vw;--v36-y:-6vh;--v36-duration:54s;--v36-delay:-9s}
.christmas-overlay .christmas-item:nth-child(49){top:55.0%!important;left:44.0%!important;right:auto!important;bottom:auto!important;font-size:21px!important;--v36-x:-10vw;--v36-y:-8vh;--v36-duration:65s;--v36-delay:-26s}
.christmas-overlay .christmas-item:nth-child(50){top:15.0%!important;left:81.0%!important;right:auto!important;bottom:auto!important;font-size:17px!important;--v36-x:7vw;--v36-y:-10vh;--v36-duration:76s;--v36-delay:-43s}
.christmas-overlay .christmas-item:nth-child(51){top:68.0%!important;left:21.0%!important;right:auto!important;bottom:auto!important;font-size:24px!important;--v36-x:-5vw;--v36-y:-12vh;--v36-duration:53s;--v36-delay:-60s}
.christmas-overlay .christmas-item:nth-child(52){top:28.0%!important;left:58.0%!important;right:auto!important;bottom:auto!important;font-size:20px!important;--v36-x:12vw;--v36-y:11vh;--v36-duration:64s;--v36-delay:-77s}
.christmas-overlay .christmas-item:nth-child(53){top:81.0%!important;left:95.0%!important;right:auto!important;bottom:auto!important;font-size:16px!important;--v36-x:9vw;--v36-y:9vh;--v36-duration:75s;--v36-delay:-15s}
.christmas-overlay .christmas-item:nth-child(54){top:41.0%!important;left:35.0%!important;right:auto!important;bottom:auto!important;font-size:23px!important;--v36-x:-12vw;--v36-y:7vh;--v36-duration:52s;--v36-delay:-32s}
.christmas-overlay .christmas-item:nth-child(55){top:94.0%!important;left:72.0%!important;right:auto!important;bottom:auto!important;font-size:19px!important;--v36-x:5vw;--v36-y:5vh;--v36-duration:63s;--v36-delay:-49s}
.christmas-overlay .christmas-item:nth-child(56){top:54.0%!important;left:12.0%!important;right:auto!important;bottom:auto!important;font-size:15px!important;--v36-x:-7vw;--v36-y:3vh;--v36-duration:74s;--v36-delay:-66s}
.christmas-overlay .christmas-item:nth-child(57){top:14.0%!important;left:49.0%!important;right:auto!important;bottom:auto!important;font-size:22px!important;--v36-x:10vw;--v36-y:1vh;--v36-duration:51s;--v36-delay:-4s}
@media(prefers-reduced-motion:reduce){.christmas-item{animation:none!important}}

/* ===== BOOKING · DARK LUXURY VIOLET ===== */

#bookingSection{
 background:
  radial-gradient(ellipse at 50% 0%,#34204d 0%,#1b102b 48%,#080611 100%) !important;
 color:#fff;
}

#bookingSection .booking-inner{
 width:100%;
 max-width:460px;
 height:100%;
 min-height:0;
 margin:0 auto;
 padding:7px 12px 5px;
 display:flex;
 flex-direction:column;
 gap:5px;
 overflow:hidden;
}

#bookingSection .booking-brand{
 flex-shrink:0;
 text-align:center;
 color:#c9a6e8;
 font-size:9px;
 letter-spacing:4px;
 margin-bottom:1px;
}

#bookingSection h2{
 color:#f3e8ff;
 font-family:Georgia,serif;
 font-size:21px;
 font-weight:400;
 letter-spacing:.3px;
 text-shadow:0 0 12px rgba(183,125,255,.35);
 margin:0;
 line-height:1.2;
}

#bookingSection p{
 color:#cbb9dc;
 font-size:11px;
 margin:0 0 3px;
}

#bookingSection .booking-section-title{
 display:flex;
 align-items:center;
 justify-content:space-between;
 gap:8px;
 color:#ead9fa;
 font-size:12px;
 font-weight:600;
 flex-shrink:0;
}

#bookingSection .booking-section-title small{
 color:#a995bd;
 font-size:9px;
 font-weight:400;
}

#bookingServices{
 display:grid;
 grid-template-columns:repeat(2,minmax(0,1fr));
 gap:5px;
 flex-shrink:0;
}

#bookingSection .service-option{
 min-width:0;
 min-height:38px;
 box-sizing:border-box;
 display:flex !important;
 align-items:center;
 gap:7px;
 padding:5px 7px;
 margin:0 !important;
 border:1px solid rgba(169,126,207,.38);
 border-radius:10px;
 background:linear-gradient(135deg,rgba(102,66,139,.22),rgba(25,15,39,.72));
 color:#eee2fa;
 font-size:10px;
 line-height:1.2;
 font-weight:400 !important;
 transition:.2s ease;
}

#bookingSection .service-option:has(input:checked){
 border-color:#c49ae9;
 background:linear-gradient(135deg,rgba(139,91,184,.42),rgba(66,39,91,.65));
 box-shadow:0 0 10px rgba(169,112,225,.2);
}

#bookingSection .service-option input{
 width:15px !important;
 height:15px;
 flex:0 0 15px;
 margin:0 !important;
 accent-color:#bd91e8;
}

#bookingSection .booking-fields{
 display:grid;
 grid-template-columns:repeat(2,minmax(0,1fr));
 gap:9px;
 flex-shrink:0;
}

#bookingSection .booking-field{
 min-width:0;
}

#bookingSection .booking-field label,
#bookingSection .booking-main-label{
 display:block;
 color:#dfc8f3;
 font-size:10px;
 font-weight:500;
 margin:2px 0 4px;
}

#bookingSection .booking-field select{
 width:100%;
 min-width:0;
 height:36px;
 box-sizing:border-box;
 padding:0 8px;
 margin:0;
 border:1px solid rgba(174,132,211,.55);
 border-radius:9px;
 background:#21152f;
 color:#f5eaff;
 font-size:10px;
}

#bookingSection .booking-main-label{
 flex-shrink:0;
 margin:2px 0 1px;
}

#bookingSection .booking-calendar{
 width:100%;
 box-sizing:border-box;
 padding:6px 7px;
 border:1px solid rgba(174,132,211,.42);
 border-radius:12px;
 background:rgba(15,9,25,.58);
 box-shadow:inset 0 0 15px rgba(130,83,170,.08);
 flex-shrink:0;
}

#bookingSection .calendar-header{
 display:grid;
 grid-template-columns:32px minmax(0,1fr) 32px;
 align-items:center;
 gap:7px;
 margin-bottom:5px;
}

#bookingSection .calendar-header button{
 width:30px !important;
 height:27px;
 padding:0 !important;
 margin:0 !important;
 border:1px solid rgba(190,148,225,.45);
 border-radius:8px;
 background:#281a39;
 color:#e7cdfd;
 box-shadow:none;
 font-size:18px;
}

#bookingSection #calendarMonth{
 color:#f0e2ff;
 font-size:11px;
 font-weight:500;
 text-align:center;
 text-transform:capitalize;
}

#bookingSection .calendar-weekdays,
#bookingSection .calendar-days{
 display:grid;
 grid-template-columns:repeat(7,minmax(0,1fr));
 gap:4px;
 text-align:center;
}

#bookingSection .calendar-weekdays{
 color:#a994bd;
 font-size:9px;
 margin-bottom:4px;
}

#bookingSection .calendar-day{
 width:100% !important;
 height:25px;
 min-width:0 !important;
 padding:0 !important;
 margin:0 !important;
 border:1px solid rgba(170,132,204,.12);
 border-radius:7px !important;
 background:rgba(255,255,255,.035);
 color:#e8d9f5;
 box-shadow:none;
 font-size:10px;
}

#bookingSection .calendar-day.available{
 background:rgba(133,83,174,.25);
 border-color:rgba(190,148,225,.55);
 color:#f0dcff;
 box-shadow:0 0 7px rgba(164,103,214,.12);
}

#bookingSection .calendar-day.selected{
 background:linear-gradient(135deg,#bd91e8,#8054a8);
 border-color:#e0c3ff;
 color:#fff;
 box-shadow:0 0 12px rgba(184,132,235,.4);
}

#bookingSection .calendar-day:disabled{
 opacity:.2;
}

#bookingSection #bookingSlots{
 display:flex;
 flex-wrap:wrap;
 justify-content:center;
 align-content:flex-start;
 gap:5px;
 min-height:34px;
 max-height:65px;
 overflow-y:auto;
 overflow-x:hidden;
 padding:4px;
 margin:0;
 border:1px solid rgba(174,132,211,.3);
 border-radius:10px;
 background:rgba(12,7,20,.4);
 flex:1 1 auto;
}

#bookingSection #bookingSlots button{
 width:auto;
 min-width:72px;
 min-height:29px;
 padding:5px 9px;
 margin:0;
 border:1px solid rgba(183,135,222,.55);
 border-radius:8px;
 background:rgba(105,67,139,.35);
 color:#f1e4ff;
 font-size:10px;
 box-shadow:none;
}

#bookingSection #sendBookingButton{
 width:100%;
 min-height:39px;
 flex-shrink:0;
 margin:2px 0 0;
 padding:8px 12px;
 border:1px solid #d5b5f4;
 border-radius:11px;
 background:linear-gradient(105deg,#64428c,#9564bb,#75469b);
 color:#fff;
 font-size:12px;
 font-weight:600;
 letter-spacing:.3px;
 box-shadow:0 0 12px rgba(153,101,205,.25);
}

#bookingSection #sendBookingButton:disabled{
 opacity:.55;
}

#bookingSection #bookingStatus{
 flex-shrink:0;
 min-height:12px;
 margin:0;
 color:#e8d3fa;
 font-size:10px;
 line-height:1.25;
 text-align:center;
}

@media(max-height:740px){
 #bookingSection .booking-inner{
  gap:3px;
  padding-top:4px;
 }
 #bookingSection h2{font-size:18px}
 #bookingSection .service-option{min-height:32px;font-size:9px;padding:4px 5px}
 #bookingSection .booking-field select{height:31px}
 #bookingSection .calendar-day{height:22px}
 #bookingSection #bookingSlots{max-height:48px;min-height:27px}
 #bookingSection #sendBookingButton{min-height:34px}
}


/* ===== PINK NEON: НОВЫЙ ДИЗАЙН ПРОФИЛЯ ===== */
#clientCabinet{
 background:
  radial-gradient(ellipse at 12% 8%,rgba(255,73,190,.18),transparent 38%),
  radial-gradient(ellipse at 92% 38%,rgba(55,174,255,.15),transparent 42%),
  linear-gradient(155deg,rgba(9,6,17,.91) 0%,rgba(22,11,32,.88) 52%,rgba(8,13,25,.91) 100%);
}
#clientCabinet .cabinet-inner{gap:7px}
#clientCabinet .cabinet-back{
 background:rgba(255,255,255,.045);
 border:1px solid rgba(255,133,218,.48);
 color:#ffd8f2;
 box-shadow:0 0 10px rgba(255,75,190,.12);
}
#clientCabinet .cabinet-heading{padding:1px 0 0}
#clientCabinet .cabinet-eyebrow{
 color:#ff9bdc;
 text-shadow:0 0 9px rgba(255,73,190,.5);
 letter-spacing:3px;
}
#clientCabinet .cabinet-heading h2{
 color:#fff1fb;
 font-family:Arial,sans-serif;
 font-weight:700;
 letter-spacing:.5px;
 text-shadow:0 0 7px rgba(255,103,207,.7),0 0 17px rgba(70,174,255,.32);
}
#clientCabinet .cabinet-divider{
 background:linear-gradient(90deg,transparent,#ff68c9,#72d8ff,transparent);
 box-shadow:0 0 9px rgba(255,92,198,.45);
}
#clientCabinet .cabinet-heading p{color:#d9c5e1}
#clientCabinet .cabinet-balance-card{
 position:relative;
 isolation:isolate;
 padding:12px 14px 11px;
 border:1px solid rgba(255,111,211,.78);
 border-radius:19px;
 background:
  radial-gradient(ellipse at 15% 0%,rgba(255,76,191,.17),transparent 55%),
  radial-gradient(ellipse at 100% 100%,rgba(64,177,255,.15),transparent 55%),
  linear-gradient(145deg,rgba(43,19,49,.97),rgba(13,15,30,.98));
 box-shadow:0 0 9px rgba(255,69,190,.3),0 0 23px rgba(80,143,255,.15),inset 0 1px 12px rgba(255,255,255,.045);
}
#clientCabinet .cabinet-card-label{
 color:#ffd0ef;
 font-size:12px;
 font-weight:700;
 letter-spacing:.7px;
 text-shadow:0 0 8px rgba(255,90,200,.55);
}
#clientCabinet .cabinet-balance-icon{
 width:27px;height:27px;margin:7px auto 4px;
 border:1px solid rgba(255,143,221,.8);
 border-radius:50%;
 display:grid;place-items:center;
 color:#fff0fb;
 background:radial-gradient(circle,rgba(255,91,197,.35),rgba(88,117,255,.16));
 box-shadow:0 0 8px rgba(255,81,192,.55),0 0 15px rgba(80,158,255,.25);
 font-size:15px;
}
#clientCabinet .cabinet-balance-value{
 color:#fff5ff;
 font-size:clamp(25px,7vw,32px);
 font-family:Arial,sans-serif;
 font-weight:800;
 letter-spacing:.5px;
 line-height:1.15;
 text-shadow:0 0 8px rgba(255,104,210,.62),0 0 17px rgba(90,166,255,.3);
}
#clientCabinet .cabinet-card-footnote{
 margin-top:5px;color:#a9e5ff;font-size:11px;letter-spacing:.35px;
 text-shadow:0 0 8px rgba(77,186,255,.42);
}
#clientCabinet .cabinet-earn-note{
 margin-top:3px;color:#ffb4e5;font-size:10px;letter-spacing:.2px;
 text-shadow:0 0 7px rgba(255,81,192,.35);
}
#clientCabinet .cabinet-section-heading{gap:8px;margin:4px 0 6px}
#clientCabinet .cabinet-section-heading h3{
 color:#ffe1f5;font-family:Arial,sans-serif;font-size:14px;font-weight:700;
 text-shadow:0 0 8px rgba(255,95,199,.45);
}
#clientCabinet .cabinet-section-line{
 background:linear-gradient(90deg,transparent,rgba(255,105,205,.72),rgba(92,190,255,.48));
}
#clientCabinet #cabinetBonusHistory,
#clientCabinet #cabinetBookingHistory{
 gap:6px;scrollbar-color:rgba(255,112,208,.48) transparent;
}
#clientCabinet #cabinetBonusHistory .notice,
#clientCabinet #cabinetBookingHistory .notice{
 border:1px solid rgba(255,111,211,.28);
 border-radius:13px;
 background:linear-gradient(115deg,rgba(61,27,62,.82),rgba(15,21,39,.94));
 color:#fff0fb;
 box-shadow:0 0 9px rgba(255,75,190,.09),inset 0 1px 7px rgba(255,255,255,.035);
}
#clientCabinet #cabinetBonusHistory small{color:#9bdfff}
#clientCabinet .cabinet-info-button{
 flex:0 0 auto;width:100%;min-height:42px;
 display:flex;align-items:center;justify-content:center;gap:10px;
 margin:2px 0 0;padding:8px 13px;
 border:1px solid rgba(119,208,255,.82);border-radius:14px;
 background:linear-gradient(105deg,rgba(255,91,192,.24),rgba(120,105,255,.2),rgba(65,185,255,.22));
 color:#fff2fb;font-size:12px;font-weight:700;letter-spacing:.2px;
 box-shadow:0 0 8px rgba(255,80,190,.3),0 0 17px rgba(65,174,255,.2),inset 0 1px 7px rgba(255,255,255,.08);
}
#clientCabinet .cabinet-info-icon{color:#ff9de0;font-size:18px;text-shadow:0 0 9px #ff61c7}
#clientCabinet .cabinet-info-arrow{color:#91e0ff;font-size:16px}
#clientCabinet .cabinet-footer{color:#b6a2c6;letter-spacing:2px}
.coin-info-overlay{
 display:none;position:fixed;inset:0;z-index:40;
 align-items:center;justify-content:center;padding:16px;
 background:rgba(4,3,12,.82);backdrop-filter:blur(9px);
}
.coin-info-overlay.open{display:flex}
.coin-info-modal{
 position:relative;width:min(100%,360px);padding:27px 19px 18px;
 border:1px solid rgba(255,112,210,.75);border-radius:22px;
 background:
  radial-gradient(ellipse at 0% 0%,rgba(255,73,190,.2),transparent 52%),
  radial-gradient(ellipse at 100% 100%,rgba(62,176,255,.16),transparent 52%),
  linear-gradient(145deg,#24122d,#0d1020);
 box-shadow:0 0 14px rgba(255,75,190,.34),0 0 32px rgba(62,166,255,.2);
 text-align:center;
}
.coin-info-close{
 position:absolute;top:9px;right:10px;width:30px;height:30px;padding:0;
 border:1px solid rgba(255,145,220,.45);border-radius:50%;
 background:rgba(255,255,255,.06);color:#fff;font-size:21px;box-shadow:none;
}
.coin-info-kicker{color:#ff9bdc;font-size:9px;letter-spacing:3px}
.coin-info-modal h2{
 margin:9px 0 12px;color:#fff0fa;font-size:21px;
 text-shadow:0 0 10px rgba(255,86,195,.55);
}
.coin-info-modal p{color:#e7d8ed;font-size:12px;line-height:1.5}
.coin-info-rule{
 display:flex;flex-direction:column;gap:5px;margin:12px 0;padding:12px;
 border:1px solid rgba(255,113,207,.38);border-radius:13px;background:rgba(255,255,255,.045);
}
.coin-info-rule strong{color:#ffb4e5;font-size:17px;text-shadow:0 0 8px rgba(255,81,192,.4)}
.coin-info-rule span{color:#e8dced;font-size:11px;line-height:1.4}
.coin-info-rule-accent{border-color:rgba(107,205,255,.48)}
.coin-info-rule-accent strong{color:#a9e7ff;text-shadow:0 0 8px rgba(80,185,255,.45)}
.coin-info-done{
 width:100%;min-height:39px;margin-top:7px;
 border:1px solid rgba(255,149,220,.78);border-radius:12px;
 background:linear-gradient(105deg,rgba(255,93,193,.8),rgba(116,119,255,.78),rgba(72,184,255,.78));
 color:#fff;font-size:12px;
 box-shadow:0 0 10px rgba(255,78,190,.3),0 0 15px rgba(65,171,255,.2);
}
/* Только в профиле: оставляем примерно половину праздничных элементов и делаем их тише. */
body.profile-open .christmas-item:nth-child(odd){display:none!important}
body.profile-open .christmas-item:nth-child(even){
 opacity:.25!important;
 filter:drop-shadow(0 0 4px rgba(255,105,205,.35)) drop-shadow(0 0 6px rgba(80,175,255,.22))!important;
}
@media(max-height:700px){
 #clientCabinet .cabinet-inner{gap:4px}
 #clientCabinet .cabinet-balance-card{padding:8px 10px}
 #clientCabinet .cabinet-balance-icon{margin:4px auto 3px}
 #clientCabinet .cabinet-section-heading{margin:2px 0 3px}
 #clientCabinet .cabinet-info-button{min-height:36px;padding:6px 10px}
 #clientCabinet .cabinet-footer{display:none}
}


/* Уведомление при попытке записи без выбранной услуги */
.booking-toast{
 position:fixed;left:50%;bottom:calc(88px + env(safe-area-inset-bottom));
 transform:translate(-50%,14px);width:min(calc(100% - 32px),360px);
 padding:14px 18px;border:1px solid rgba(202,170,255,.82);border-radius:16px;
 background:linear-gradient(120deg,rgba(49,31,78,.98),rgba(24,18,48,.98));
 color:#fff4ff;text-align:center;font:600 14px/1.4 Arial,sans-serif;
 box-shadow:0 0 12px rgba(151,82,255,.42),0 0 28px rgba(76,127,255,.25);
 z-index:1000;opacity:0;visibility:hidden;pointer-events:none;
 transition:opacity .2s ease,transform .2s ease,visibility .2s;
}
.booking-toast.show{opacity:1;visibility:visible;transform:translate(-50%,0)}
.booking-toast strong{display:block;color:#e3c5ff;font-size:15px;margin-bottom:3px}

</style>
</head>
<body>
<div class="christmas-overlay" aria-hidden="true">
  <span class="christmas-item tree-a">🎄</span>
  <span class="christmas-item star-a">⭐</span>
  <span class="christmas-item candy-a">🍬</span>
  <span class="christmas-item snow-a">❄️</span>
  <span class="christmas-item tree-b">🎄</span>
  <span class="christmas-item star-b">✨</span>
  <span class="christmas-item candy-b">🍭</span>
  <span class="christmas-item bow-a">🎀</span>
  <span class="christmas-item star-c">✦</span>
  <span class="christmas-item snow-b">❄️</span>
  <span class="christmas-item gift-a">🎁</span>
  <span class="christmas-item bell-a">🔔</span>

  <span class="christmas-item candy-c">🍭</span>
  <span class="christmas-item snow-c">❄️</span>
  <span class="christmas-item star-d">✨</span>
  <span class="christmas-item gift-b">🎀</span>
  <span class="christmas-item snow-d">🌟</span>
  <span class="christmas-item extra-candy-a">🍬</span>
  <span class="christmas-item extra-cane-a">🍭</span>
  <span class="christmas-item extra-tree-a">🎄</span>

  <span class="christmas-item extra-star-a">✨</span>
  <span class="christmas-item extra-gift-a">🎁</span>
  <span class="christmas-item extra-cane-b">🍬</span>
  <span class="christmas-item extra-snow-a">❄️</span>
  <span class="christmas-item extra-tree-b">🎄</span>
  <span class="christmas-item extra-star-b">⭐</span>
  <span class="christmas-item extra-bow-b">🎀</span>
  <span class="christmas-item extra-chocolate-a">🍫</span>
  <span class="christmas-item extra-chocolate-b">🍫</span>
  <span class="christmas-item extra-tree-c">🎄</span>
  <span class="christmas-item extra-candy-b">🍬</span>
  <span class="christmas-item extra-lollipop-a">🍭</span>
  <span class="christmas-item extra-gift-b">🎁</span>
  <span class="christmas-item extra-bow-c">🎀</span>
  <span class="christmas-item extra-cane-c">🍭</span>
  <span class="christmas-item extra-chocolate-c">🍫</span>
  <span class="christmas-item extra-tree-d">🎄</span>
  <span class="christmas-item extra-snow-b">❄️</span>

  <!-- Дополнительный плавающий декор: увеличено примерно в 2,5 раза -->
  <span class="christmas-item extra-float-37" style="position:absolute;top:12%;left:9%;font-size:15px;opacity:0.32;--drift-x:9vw;--drift-y:7vh;--drift-duration:54s;--drift-delay:-3s;">🎀</span>
  <span class="christmas-item extra-float-38" style="position:absolute;top:49%;left:62%;font-size:18px;opacity:0.35;--drift-x:-14vw;--drift-y:-14vh;--drift-duration:65s;--drift-delay:-16s;">✨</span>
  <span class="christmas-item extra-float-39" style="position:absolute;top:86%;left:26%;font-size:21px;opacity:0.39;--drift-x:19vw;--drift-y:-11vh;--drift-duration:76s;--drift-delay:-29s;">🍭</span>
  <span class="christmas-item extra-float-40" style="position:absolute;top:32%;left:79%;font-size:15px;opacity:0.43;--drift-x:-13vw;--drift-y:8vh;--drift-duration:58s;--drift-delay:-42s;">🎁</span>
  <span class="christmas-item extra-float-41" style="position:absolute;top:69%;left:43%;font-size:18px;opacity:0.46;--drift-x:18vw;--drift-y:-15vh;--drift-duration:69s;--drift-delay:-55s;">🎄</span>
  <span class="christmas-item extra-float-42" style="position:absolute;top:15%;left:7%;font-size:21px;opacity:0.32;--drift-x:-12vw;--drift-y:-12vh;--drift-duration:80s;--drift-delay:-68s;">🍫</span>
  <span class="christmas-item extra-float-43" style="position:absolute;top:52%;left:60%;font-size:15px;opacity:0.35;--drift-x:17vw;--drift-y:9vh;--drift-duration:62s;--drift-delay:-14s;">🎀</span>
  <span class="christmas-item extra-float-44" style="position:absolute;top:89%;left:24%;font-size:18px;opacity:0.39;--drift-x:-11vw;--drift-y:-16vh;--drift-duration:73s;--drift-delay:-27s;">🍭</span>
  <span class="christmas-item extra-float-45" style="position:absolute;top:35%;left:77%;font-size:21px;opacity:0.43;--drift-x:16vw;--drift-y:-13vh;--drift-duration:55s;--drift-delay:-40s;">🍬</span>
  <span class="christmas-item extra-float-46" style="position:absolute;top:72%;left:41%;font-size:15px;opacity:0.46;--drift-x:-10vw;--drift-y:10vh;--drift-duration:66s;--drift-delay:-53s;">🎄</span>
  <span class="christmas-item extra-float-47" style="position:absolute;top:18%;left:5%;font-size:18px;opacity:0.32;--drift-x:15vw;--drift-y:-7vh;--drift-duration:77s;--drift-delay:-66s;">⭐</span>
  <span class="christmas-item extra-float-48" style="position:absolute;top:55%;left:58%;font-size:21px;opacity:0.35;--drift-x:-9vw;--drift-y:-14vh;--drift-duration:59s;--drift-delay:-12s;">🎁</span>
  <span class="christmas-item extra-float-49" style="position:absolute;top:92%;left:22%;font-size:15px;opacity:0.39;--drift-x:14vw;--drift-y:11vh;--drift-duration:70s;--drift-delay:-25s;">✨</span>
  <span class="christmas-item extra-float-50" style="position:absolute;top:38%;left:75%;font-size:18px;opacity:0.43;--drift-x:-19vw;--drift-y:-8vh;--drift-duration:81s;--drift-delay:-38s;">🍭</span>
  <span class="christmas-item extra-float-51" style="position:absolute;top:75%;left:39%;font-size:21px;opacity:0.46;--drift-x:13vw;--drift-y:-15vh;--drift-duration:63s;--drift-delay:-51s;">🎁</span>
  <span class="christmas-item extra-float-52" style="position:absolute;top:21%;left:92%;font-size:15px;opacity:0.32;--drift-x:-18vw;--drift-y:12vh;--drift-duration:74s;--drift-delay:-64s;">🍫</span>
  <span class="christmas-item extra-float-53" style="position:absolute;top:58%;left:56%;font-size:18px;opacity:0.35;--drift-x:12vw;--drift-y:-9vh;--drift-duration:56s;--drift-delay:-10s;">🍫</span>
  <span class="christmas-item extra-float-54" style="position:absolute;top:4%;left:20%;font-size:21px;opacity:0.39;--drift-x:-17vw;--drift-y:-16vh;--drift-duration:67s;--drift-delay:-23s;">🎀</span>
  <span class="christmas-item extra-float-55" style="position:absolute;top:41%;left:73%;font-size:15px;opacity:0.43;--drift-x:11vw;--drift-y:13vh;--drift-duration:78s;--drift-delay:-36s;">🍭</span>
                                                                      </div>
<div class="page" id="homeScreen">
 <div class="garland">
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
  <span class="bulb"></span><span class="bulb"></span><span class="bulb"></span>
  <span class="bulb"></span>
 </div>
<div class="ornaments">✦ · ✧ · ✦</div>
 <h1>ANDREEVA HAIR LAB</h1>
 <div class="subtitle">
  <span class="subtitle-intro">Приветики! Это колесо фортуны от Насти Андреевой.</span>
  <span class="subtitle-prompt">Готова узнать, какой подарок тебя ждёт?</span>
 </div>
<div class="ornaments">✧ · ✦ · ✧</div>
 <div class="wheel-wrap" id="wheelWrap">
  <div class="pointer"></div>
  <div class="wheel-frame">
   <svg viewBox="0 0 400 400">
    <g id="wheel"></g>
    <circle class="center" cx="200" cy="200" r="32"/>
    <text x="200" y="205" fill="#f3d8ff" font-size="15" text-anchor="middle">★</text>
   </svg>
  </div>
 </div>
<div class="ornaments" id="wheelDecor">✦ · ✧ · ✦ · ✧</div>
 <button id="spinButton" onclick="spin()">Крутить колесо!</button>
 <div id="status"></div>
 <div class="note" id="wheelNote">Один Telegram-аккаунт — один подарок </div>
 <button id="openBookingButton" onclick="openBooking()">Записаться онлайн 💜</button>
 <button id="shareButton" onclick="shareWheel()"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg> Поделиться с подругой</button>
</div>

<div id="clientCabinet" style="display:none;">
 <div class="booking-inner cabinet-inner">

  <button class="cabinet-back" type="button" onclick="showPrizes()">
   <span>←</span> К призам
  </button>

  <div class="cabinet-heading">
   <div class="cabinet-eyebrow">ANDREEVA HAIR LAB</div>
   <h2>Мой профиль</h2>
   <div class="cabinet-divider"></div>
   <p>Твоя красота. Твои привилегии.</p>
  </div>

  <section class="cabinet-balance-card">
   <div class="cabinet-card-label">Доступно коинов</div>
   <div class="cabinet-balance-icon" id="cabinetCoinIcon" aria-hidden="true">✦</div>
   <div class="cabinet-balance-value" id="cabinetBalance">Загружаем баланс…</div>
   <div class="cabinet-card-footnote">1 коин = 1 рубль</div>
   <div class="cabinet-earn-note">25 коинов за каждые полные 500 ₽</div>
  </section>

  <section class="cabinet-section">
   <div class="cabinet-section-heading">
    <span class="cabinet-section-line"></span>
    <h3>История коинов</h3>
    <span class="cabinet-section-line"></span>
   </div>
   <div id="cabinetBonusHistory">Загрузка…</div>
  </section>

  <section class="cabinet-section">
   <div class="cabinet-section-heading">
    <span class="cabinet-section-line"></span>
    <h3>История посещений</h3>
    <span class="cabinet-section-line"></span>
   </div>
   <div id="cabinetBookingHistory">Загрузка…</div>
  </section>

  <button class="cabinet-info-button" type="button" onclick="openCoinInfo()">
   <span class="cabinet-info-icon">✧</span>
   <span>Что такое коины?</span>
   <span class="cabinet-info-arrow">→</span>
  </button>

  <div class="cabinet-footer">WITH LOVE · ANDREEVA HAIR LAB</div>

 </div>
</div>

<div class="coin-info-overlay" id="coinInfoModal" onclick="closeCoinInfo(event)" aria-hidden="true">
 <div class="coin-info-modal" role="dialog" aria-modal="true" aria-labelledby="coinInfoTitle">
  <button class="coin-info-close" type="button" onclick="closeCoinInfo()" aria-label="Закрыть">×</button>
  <div class="coin-info-kicker">ANDREEVA HAIR LAB</div>
  <h2 id="coinInfoTitle">Что такое коины?</h2>
  <p>Коины — это бонусы, которые ты получаешь за посещение ANDREEVA HAIR LAB.</p>
  <div class="coin-info-rule">
   <strong>25 коинов</strong>
   <span>за каждые полные 500 ₽ фактической оплаты</span>
  </div>
  <div class="coin-info-rule coin-info-rule-accent">
   <strong>1 коин = 1 рубль</strong>
   <span>Используй накопленные коины, чтобы получить скидку на следующую процедуру.</span>
  </div>
  <button class="coin-info-done" type="button" onclick="closeCoinInfo()">Понятно</button>
 </div>
</div>


<div id="bookingSection">
 <div class="booking-inner">

  <div class="booking-brand">ANDREEVA HAIR LAB</div>

  <h2>Запись на процедуру</h2>
  <p>Выбери услуги и удобное время</p>

  <div class="booking-section-title">
   <span>Услуги</span>
   <small>Можно выбрать несколько</small>
  </div>

  <div id="bookingServices">
   <label class="service-option"><input type="checkbox" value="keratin">Кератин / Ботокс</label>
   <label class="service-option"><input type="checkbox" value="cold_restoration">Холодное восстановление</label>
   <label class="service-option"><input type="checkbox" value="spa">SPA-уход</label>
   <label class="service-option"><input type="checkbox" value="consultation">Консультация</label>
   <label class="service-option"><input type="checkbox" value="trimming">Подравнивание кончиков</label>
   <label class="service-option"><input type="checkbox" value="total_reconstruction">Тотальная реконструкция волос</label>
  </div>

  <div class="booking-fields">
   <div class="booking-field">
    <label for="hairLength">Длина волос</label>
    <select id="hairLength">
     <option value="">Выберите длину</option>
     <option value="0">Определит мастер</option>
     <option value="35">До 35 см</option>
     <option value="45">35–45 см</option>
     <option value="55">45–55 см</option>
     <option value="65">55–65 см</option>
     <option value="75">65–75 см</option>
     <option value="80">Более 75 см</option>
    </select>
   </div>

   <div class="booking-field">
    <label for="hairThickness">Густота волос</label>
    <select id="hairThickness">
     <option value="">Определит мастер</option>
     <option value="8">7–8 см</option>
     <option value="10">9–10 см</option>
     <option value="11">11 см</option>
     <option value="12">12 см</option>
     <option value="13">Более 12 см</option>
    </select>
   </div>
  </div>

  <label class="booking-main-label">Выбери день записи</label>

  <div id="bookingCalendar" class="booking-calendar">
   <div class="calendar-header">
    <button type="button" id="calendarPrev">‹</button>
    <div id="calendarMonth">Загрузка...</div>
    <button type="button" id="calendarNext">›</button>
   </div>
   <div class="calendar-weekdays">
    <span>Пн</span><span>Вт</span><span>Ср</span>
    <span>Чт</span><span>Пт</span><span>Сб</span><span>Вс</span>
   </div>
   <div id="calendarDays" class="calendar-days"></div>
  </div>

  <label class="booking-main-label">Свободное время</label>
  <div id="bookingSlots"></div>

  <button id="sendBookingButton" onclick="sendBooking()">Записаться →</button>
  <div id="bookingStatus"></div>

 </div>
</div>


<div id="informationSection">
 <div class="information-inner">
  <button class="price-list-entry" type="button" onclick="openPriceList()" aria-label="Открыть прайс-лист">
   <img src="/static/price_list_andreeva.png" alt="Прайс-лист ANDREEVA HAIR LAB" loading="eager">
   <span class="price-list-caption">PRICE LIST · НАЖМИ, ЧТОБЫ УВЕЛИЧИТЬ</span>
  </button>
  <div class="price-scroll-hint" aria-hidden="true">
   <span>ЛИСТАЙ ВНИЗ</span>
   <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v15"/><path d="m6 13 6 6 6-6"/></svg>
  </div>
  <div class="information-eyebrow">ANDREEVA HAIR LAB</div>
  <h2>Контакты и информация</h2>
  <p class="information-intro">Будем рады видеть тебя! Свяжись с нами удобным способом.</p>
  <div class="information-list">
   <a class="information-item" href="tel:+79965632950">
    <span class="information-icon"><svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h4l2 5-2.5 1.5a15 15 0 0 0 6 6L16 13l5 2v4c0 1.1-.9 2-2 2C10 21 3 14 3 5c0-1.1.9-2 2-2Z"/></svg></span><span><small>Телефон</small><strong>8 996 563-29-50</strong></span><span class="information-arrow"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></span>
   </a>
   <div class="information-item information-static">
    <span class="information-icon">⌖</span><span><small>Адрес</small><strong>Новокузнечихинская, 10</strong></span>
   </div>
   <a class="information-item" href="https://www.instagram.com/andreeva.hair.lab?evlk=ZzIzbDBiN2J1aDIw" target="_blank" rel="noopener noreferrer">
    <span class="information-icon">◎</span><span><small>Instagram</small><strong>andreeva.hair.lab</strong></span><span class="information-arrow"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></span>
   </a>
   <a class="information-item" href="https://t.me/nastaybluu" target="_blank" rel="noopener noreferrer">
    <span class="information-icon"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M21.4 4.6 18.2 19c-.2 1-.8 1.2-1.6.7l-4.5-3.3-2.2 2.1c-.2.2-.4.4-.8.4l.3-4.6 8.4-7.6c.4-.4-.1-.6-.6-.2L6.8 13.2 2.4 11.8c-1-.3-1-1 .2-1.5L20 3.6c.8-.3 1.6.2 1.4 1Z"/></svg></span><span><small>Telegram мастера</small><strong>@nastaybluu</strong></span><span class="information-arrow"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></span>
   </a>
   <a class="information-item" href="https://t.me/andreevahairlab" target="_blank" rel="noopener noreferrer">
    <span class="information-icon"><svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true"><path d="M21.4 4.6 18.2 19c-.2 1-.8 1.2-1.6.7l-4.5-3.3-2.2 2.1c-.2.2-.4.4-.8.4l.3-4.6 8.4-7.6c.4-.4-.1-.6-.6-.2L6.8 13.2 2.4 11.8c-1-.3-1-1 .2-1.5L20 3.6c.8-.3 1.6.2 1.4 1Z"/></svg></span><span><small>Telegram-канал</small><strong>@andreevahairlab</strong></span><span class="information-arrow"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></span>
   </a>
   <a class="information-item" href="https://vk.com/nastyabluu" target="_blank" rel="noopener noreferrer">
    <span class="information-icon">вк</span><span><small>ВКонтакте</small><strong>@nastyabluu</strong></span><span class="information-arrow"><svg class="external-link-svg" viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13 5h6v6"/><path d="M19 5 10 14"/><path d="M18 13v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg></span>
   </a>
  </div>
  <div class="information-footer">WITH LOVE · ANDREEVA HAIR LAB</div>
 </div>
</div>
<div id="priceListViewer" onclick="closePriceList(event)" aria-label="Просмотр прайс-листа">
 <button id="priceListViewerClose" type="button" onclick="closePriceList(event)" aria-label="Закрыть">×</button>
 <img src="/static/price_list_andreeva.png" alt="Прайс-лист ANDREEVA HAIR LAB">
</div>
<div id="celebration"></div>
<div class="overlay" id="overlay">
 <div class="new-year-greeting">С Наступающим Новым Годом! 🎄</div>
 <div class="modal">
  <button class="close-modal" aria-label="Закрыть" onclick="closePrize()">×</button>
  <div class="ornaments">⭐ 🎀 ⭐</div>
  <h2>Поздравляю! 🎉</h2>
  <div class="prize" id="prize"></div>
  <p>Это твой подарок от ANDREEVA HAIR LAB! 💛<br><br>
  Сохрани своё кодовое слово и покажи его при записи. Буду рада видеть тебя и подарить твоим волосам ещё больше красоты!</p>
  <div class="code" id="code"></div>
  <button onclick="copyCode()">Скопировать кодовое слово</button>
 </div>
</div>
<script>
const tg=window.Telegram?.WebApp||null;
if(tg){tg.ready();tg.expand();}
const SHARE_URL="https://t.me/andreevawheelbot";
const SHARE_TEXT="Попробуй получить подарок от ANDREEVA HAIR LAB 💜";
let currentCode="";
let spinning=false;
let rotation=0;
let selectedBookingSlot=null;
let selectedBookingDate=null;
let calendarMonthDate=null;
let availableBookingDates=new Set();
let wheelSectors=[];
let wheelEnabled=true;
let appSettings={};
function safeText(value){return String(value??"");}
function escapeHtml(value){
 return String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
}
function setStatus(message){document.getElementById("status").textContent=message;}
function wait(ms){return new Promise(resolve=>setTimeout(resolve,ms));}


/* Dark Luxury Violet — спокойная сливово-фиолетовая палитра */
const NEON_COLORS=[
 "#241632", // глубокая слива
 "#302044", // тёмный фиолетовый
 "#3B2854", // аметист
 "#493365"  // приглушённая лаванда
];

function sectorColor(color,index){
 return NEON_COLORS[index%NEON_COLORS.length];
}

/* Каждая подпись — строго одна строка вдоль радиуса сектора */

function renderWheel(sectors){
 const group=document.getElementById("wheel");
 group.innerHTML="";
 const count=sectors.length;
 if(!count)return;

 const step=360/count;
 const ns="http://www.w3.org/2000/svg";
 const textColor=/^#[0-9a-f]{6}$/i.test(appSettings.wheel_text_color||"")
  ?appSettings.wheel_text_color:"#FFFFFF";

 sectors.forEach((sector,index)=>{
  const start=-90+index*step;
  const end=start+step;

  const x1=200+200*Math.cos(start*Math.PI/180);
  const y1=200+200*Math.sin(start*Math.PI/180);
  const x2=200+200*Math.cos(end*Math.PI/180);
  const y2=200+200*Math.sin(end*Math.PI/180);

  const path=document.createElementNS(ns,"path");
  path.setAttribute("class","sector");
  path.setAttribute("fill",sectorColor(sector.color,index));
  path.setAttribute("d",`M 200 200 L ${x1} ${y1} A 200 200 0 ${step>180?1:0} 1 ${x2} ${y2} Z`);
  group.appendChild(path);

  const middle=start+step/2;
  const radians=middle*Math.PI/180;
  const radius=count>9?132:126;
  const tx=200+radius*Math.cos(radians);
  const ty=200+radius*Math.sin(radians);

  const label=document.createElementNS(ns,"text");
  label.setAttribute("class","prize-label");
  label.setAttribute("x",tx);
  label.setAttribute("y",ty);
  label.setAttribute("fill",textColor);
  label.setAttribute("text-anchor","middle");
  label.setAttribute("dominant-baseline","middle");

  let labelAngle=middle;
  const normalizedAngle=((labelAngle%360)+360)%360;
  if(normalizedAngle>90&&normalizedAngle<270){
   labelAngle+=180;
  }

  label.setAttribute("transform",`rotate(${labelAngle},${tx},${ty})`);

  const fontSize=count>9?12.5:18;
  const maxTextWidth=count>9?64:112;
  const lineHeight=fontSize*1.15;

  label.setAttribute("font-size",fontSize);
  group.appendChild(label);

  const name=safeText(sector.name||"Подарок")
   .trim()
   .replace(/\s+/g," ");

  const words=name.split(" ");
  const lines=[];
  let currentLine="";

  words.forEach(word=>{
   const test=currentLine?currentLine+" "+word:word;
   label.textContent=test;

   if(label.getComputedTextLength()<=maxTextWidth){
    currentLine=test;
   }else{
    if(currentLine)lines.push(currentLine);
    currentLine=word;
   }
  });

  if(currentLine)lines.push(currentLine);

  const finalLines=lines.length>3
   ?[lines.slice(0,2).join(" "),lines.slice(2).join(" ")]
   :lines;

  label.innerHTML="";

  finalLines.forEach((line,lineIndex)=>{
   const tspan=document.createElementNS(ns,"tspan");
   tspan.setAttribute("x",tx);
   tspan.setAttribute("dy",lineIndex===0
    ?-((finalLines.length-1)*lineHeight/2)
    :lineHeight);
   tspan.textContent=line;
   label.appendChild(tspan);
  });
 });
}

function applySettings(settings){
 appSettings=settings||{};
 const appColor=settings.app_background;
 const textColor=settings.wheel_text_color;
 if(/^#[0-9a-f]{6}$/i.test(appColor||"")){
  document.body.style.background=`radial-gradient(ellipse at 50% 20%, ${appColor} 0%, ${appColor} 45%, #10091c 100%)`;
 }
 /* Неоновый обод и цвета секторов задаются дизайном колеса */
 document.querySelector(".wheel-frame").style.background="";
 if(/^#[0-9a-f]{6}$/i.test(textColor||"")){
  document.documentElement.style.setProperty("--wheel-text-color",textColor);
 }
}
function applyWheelConfigData(data){
 const settings=data.settings||data;
 applySettings(settings);
 wheelEnabled=settings.wheel_enabled!==false;
 wheelSectors=Array.isArray(data.sectors)?data.sectors:
  Array.isArray(data.prizes)?data.prizes:[];
 if(wheelSectors.length)renderWheel(wheelSectors);
 document.getElementById("wheelWrap").style.display=wheelEnabled?"block":"none";
 document.getElementById("wheelDecor").style.display=wheelEnabled?"flex":"none";
 document.getElementById("spinButton").style.display=wheelEnabled?"block":"none";
 document.getElementById("wheelNote").style.display=wheelEnabled?"block":"none";
 if(!wheelEnabled){
  document.querySelector("h1").textContent="ANDREEVA HAIR LAB";
  document.querySelector(".subtitle").innerHTML="Буду рада видеть тебя в студии! ✨";
 }else if(!wheelSectors.length){
  setStatus("Не удалось загрузить сектора колеса. Попробуй обновить приложение.");
  document.getElementById("spinButton").disabled=true;
 }
}
async function loadWheelConfig(){
 /* Если сервер встроил настройки в HTML, рисуем колесо сразу — без сетевого ожидания. */
 const initialConfig=window.__INITIAL_WHEEL_CONFIG__;
 if(initialConfig&&Array.isArray(initialConfig.sectors)){
  try{
   applyWheelConfigData(initialConfig);
   return;
  }catch(error){
   console.error("Initial wheel config:",error);
  }
 }
 /* Резервный запрос для случаев, когда HTML открыт без серверной вставки. */
 try{
  const controller=new AbortController();
  const timeoutId=setTimeout(()=>controller.abort(),8000);
  let response;
  try{response=await fetch("/api/wheel/config",{signal:controller.signal,cache:"no-store"});}
  finally{clearTimeout(timeoutId);}
  const data=await response.json();
  if(!response.ok)throw new Error(data.detail||"Не удалось загрузить колесо");
  applyWheelConfigData(data);
 }catch(error){
  console.error("Wheel config:",error);
  setStatus(error.name==="AbortError"?"Сервер долго отвечает. Не удалось загрузить колесо.":"Не удалось загрузить настройки. Попробуй обновить приложение.");
 }
}
async function shareWheel(){
 const url=SHARE_URL;
 const text=SHARE_TEXT;
 try{
  if(navigator.share){
   await navigator.share({title:"ANDREEVA HAIR LAB",text,url});
   return;
  }
 }catch(error){
  if(error.name==="AbortError")return;
 }
 try{
  if(tg?.openTelegramLink){
   tg.openTelegramLink("https://t.me/share/url?url="+encodeURIComponent(url)+"&text="+encodeURIComponent(text));
   return;
  }
  if(navigator.clipboard?.writeText){
   await navigator.clipboard.writeText(url);
   alert("Ссылка на колесо скопирована 💜");
   return;
  }
  const field=document.createElement("textarea");
  field.value=url;document.body.appendChild(field);
  field.select();document.execCommand("copy");field.remove();
  alert("Ссылка на колесо скопирована 💜");
 }catch(error){
  alert("Ссылка на колесо: "+url);
 }
}
function celebrate(){
 const area=document.getElementById("celebration");
 const symbols=["⭐","✨","❄️","💜","🎀","✦","🍬"];
 area.innerHTML="";area.style.display="block";
 for(let i=0;i<78;i++){
  const piece=document.createElement("span");
  piece.className="confetti";
  piece.textContent=symbols[Math.floor(Math.random()*symbols.length)];
  piece.style.left=Math.random()*100+"%";
  piece.style.animationDuration=(2.5+Math.random()*3)+"s";
  piece.style.animationDelay=Math.random()*1.2+"s";
  piece.style.fontSize=(14+Math.random()*20)+"px";
  area.appendChild(piece);
 }
 setTimeout(()=>{area.style.display="none";area.innerHTML="";},6500);
}
function findPrizeSector(data){
 const index=Number(data.sector_index??data.sector);
 if(Number.isFinite(index)&&index>0){
  return wheelSectors.find(s=>Number(s.sector_index)===index)||wheelSectors[index-1]||null;
 }
 return wheelSectors.find(s=>
  s.name===data.prize||s.code===data.prize_code||s.code===data.code
 )||null;
}
async function spin(){
 if(spinning)return;
 if(!tg||!tg.initData){
  setStatus("Открой колесо через Telegram-бота @andreevawheelbot.");
  return;
 }
 if(!wheelEnabled){
  setStatus("Колесо сейчас временно недоступно. Но ты можешь записаться онлайн 💜");
  return;
 }
 if(!wheelSectors.length){
  setStatus("Колесо ещё загружается. Попробуй немного позже.");
  return;
 }
 spinning=true;
 const button=document.getElementById("spinButton");
 const wheel=document.getElementById("wheel");
 button.disabled=true;
 button.textContent="Колесо вращается…";
 setStatus("✨ Прислушиваемся к шёпоту удачи…");

 /* Колесо начинает двигаться сразу после нажатия, пока сервер выбирает приз. */
 rotation+=360*2;
 wheel.style.transition="transform 1.2s ease-in";
 wheel.style.transform=`rotate(${rotation}deg)`;

 try{
  const response=await fetch("/api/spin",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({init_data:tg.initData})
  });
  const data=await response.json();
  if(!response.ok)throw new Error(data.detail||"Не удалось получить результат");
  const sector=findPrizeSector(data);
  if(!sector)throw new Error("Не удалось определить сектор выигрыша. Обратись к мастеру.");
  currentCode=data.code||"";

  const index=wheelSectors.indexOf(sector);
  const step=360/wheelSectors.length;
  const target=(360-(index+0.5)*step+360)%360;
  const current=((rotation%360)+360)%360;
  const extra=(target-current+360)%360;

  /* Колесо продолжает движение и плавно останавливается на выигрышном секторе. */
  rotation+=360*8+extra;
  wheel.style.transition="none";
  void wheel.getBoundingClientRect();
  wheel.style.transition="transform 12s cubic-bezier(.10,.72,.12,1)";
  wheel.style.transform=`rotate(${rotation}deg)`;

  await wait(6000);
  setStatus("❄️ Колесо замедляется…");
  await wait(6000);

  document.getElementById("prize").textContent=data.prize||sector.name;
  document.getElementById("code").textContent=currentCode;
  document.getElementById("overlay").style.display="flex";
  celebrate();
  setStatus(data.already_played?
   "Это твой ранее сохранённый подарок 💛":
   "Твой подарок сохранён! 💛"
  );
 }catch(error){
  setStatus(error.message||"Не удалось связаться с сервером. Попробуй позже.");
 }finally{
  spinning=false;
  button.disabled=false;
  button.textContent="Крутить колесо!";
 }
}
function closePrize(){
 document.getElementById("overlay").style.display="none";
}
async function copyCode(){
 try{
  if(navigator.clipboard?.writeText){
   await navigator.clipboard.writeText(currentCode);
  }else{
   const field=document.createElement("textarea");
   field.value=currentCode;document.body.appendChild(field);
   field.select();document.execCommand("copy");field.remove();
  }
  alert("Кодовое слово скопировано! 💛");
 }catch(e){alert("Твоё кодовое слово: "+currentCode);}
}
function book(){
 const message=encodeURIComponent("Здравствуйте! Хочу записаться и воспользоваться подарком: "+currentCode);
 const url="https://t.me/nastaybluu?text="+message;
 if(tg)tg.openTelegramLink(url);else window.location.href=url;
}
function openPriceList(){
 const viewer=document.getElementById("priceListViewer");
 if(viewer){viewer.classList.add("open");document.body.style.overflow="hidden";}
}
function closePriceList(event){
 if(event && event.target!==event.currentTarget && event.target.id!=="priceListViewerClose")return;
 const viewer=document.getElementById("priceListViewer");
 if(viewer){viewer.classList.remove("open");document.body.style.overflow="";}
}
document.addEventListener("keydown",event=>{
 if(event.key==="Escape"){
  const viewer=document.getElementById("priceListViewer");
  if(viewer && viewer.classList.contains("open")){viewer.classList.remove("open");document.body.style.overflow="";}
 }
});
function setActiveNav(activeId){
 const ids=["navPrizes","navBooking","navInformation","navCabinet"];
 ids.forEach((id,index)=>{
  const button=document.getElementById(id);
  if(button)button.classList.toggle("active",id===activeId);
  if(id===activeId){
   const indicator=document.getElementById("navWaveIndicator");
   if(indicator)indicator.style.transform=`translateX(${index*100}%)`;
  }
 });
}
function showHome(){showPrizes();}
function showPrizes(){
 document.body.classList.remove("profile-open");
 document.getElementById("bookingSection").style.display="none";
 document.getElementById("clientCabinet").style.display="none";
 document.getElementById("informationSection").style.display="none";
 document.getElementById("overlay").style.display="none";
 document.getElementById("homeScreen").style.display="flex";
 setActiveNav("navPrizes");
}
function showInformation(){
 document.body.classList.remove("profile-open");
 document.getElementById("overlay").style.display="none";
 document.getElementById("homeScreen").style.display="none";
 document.getElementById("bookingSection").style.display="none";
 document.getElementById("clientCabinet").style.display="none";
 document.getElementById("informationSection").style.display="block";
 setActiveNav("navInformation");
}
async function openClientCabinet(){
 document.body.classList.add("profile-open");
 document.getElementById("overlay").style.display="none";
 document.getElementById("homeScreen").style.display="none";
 document.getElementById("bookingSection").style.display="none";
 document.getElementById("informationSection").style.display="none";
 document.getElementById("clientCabinet").style.display="block";
 setActiveNav("navCabinet");
 const balance=document.getElementById("cabinetBalance");
 const history=document.getElementById("cabinetBonusHistory");
 const bookingHistory=document.getElementById("cabinetBookingHistory");
 balance.textContent="Загружаем баланс коинов…";
 history.textContent="Загружаем историю…";
 bookingHistory.textContent="Загружаем историю посещений…";
 if(!tg||!tg.initData){
  balance.textContent="Открой приложение через Telegram.";
  history.textContent="История будет доступна после входа через Telegram.";
  bookingHistory.textContent="История посещений будет доступна после входа через Telegram.";
  return;
 }
 try{
  const response=await fetch("/api/client/bonuses",{
   method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({init_data:tg.initData})
  });
  if(!response.ok)throw new Error("Не удалось загрузить баланс.");
  const data=await response.json();
  const coins=Number(data.balance||0);
  balance.textContent=coins.toLocaleString("ru-RU");
  document.getElementById("cabinetCoinIcon").textContent="✦";
  if(!Array.isArray(data.history)||!data.history.length){
   history.textContent="Пока операций с коинами нет.";
  }else{
   history.innerHTML=data.history.map(item=>
    `<div class="notice"><strong>${escapeHtml(item.description||item.transaction_type||"Операция")}</strong> — ${Number(item.amount||0)} коинов<br><small>${item.created_at?new Date(item.created_at).toLocaleDateString("ru-RU"):""}</small></div>`
   ).join("");
  }
 }catch(error){
  balance.textContent=error.message||"Ошибка загрузки баланса.";
  history.textContent="Не удалось загрузить историю коинов.";
 }
 try{
  const bookingResponse=await fetch("/api/client/history",{
   method:"POST",headers:{"Content-Type":"application/json"},
   body:JSON.stringify({init_data:tg.initData})
  });
  if(!bookingResponse.ok)throw new Error("Не удалось загрузить записи");
  const bookingData=await bookingResponse.json();
  const appointments=bookingData.appointments||[];
  if(!appointments.length){
   bookingHistory.textContent="Пока посещений и записей нет.";
  }else{
   bookingHistory.innerHTML=appointments.map(item=>
    `<div class="notice"><strong>${item.starts_at&&!isNaN(new Date(item.starts_at).getTime())?new Date(item.starts_at).toLocaleString("ru-RU"):"Дата не указана"}</strong><br>${escapeHtml(item.services||"Услуги не указаны")}<br>Статус: ${escapeHtml(item.status||"не указан")}<br>Оплачено: ${Number(item.actual_amount||0)} ₽</div>`
   ).join("");
  }
 }catch(error){
  bookingHistory.textContent="Не удалось загрузить историю посещений.";
 }
}
function openCoinInfo(){
 const modal=document.getElementById("coinInfoModal");
 if(!modal)return;
 modal.classList.add("open");
 modal.setAttribute("aria-hidden","false");
}
function closeCoinInfo(event){
 if(event && event.target!==event.currentTarget)return;
 const modal=document.getElementById("coinInfoModal");
 if(!modal)return;
 modal.classList.remove("open");
 modal.setAttribute("aria-hidden","true");
}
let bookingCalendarInitialized=false;
function openBooking(){
 document.body.classList.remove("profile-open");
 if(!bookingCalendarInitialized){bookingCalendarInitialized=true;initBookingCalendar();}
 document.getElementById("overlay").style.display="none";
 document.getElementById("homeScreen").style.display="none";
 document.getElementById("clientCabinet").style.display="none";
 document.getElementById("informationSection").style.display="none";
 document.getElementById("bookingSection").style.display="block";
 setActiveNav("navBooking");
}
function closeBooking(){
 document.body.classList.remove("profile-open");
 document.getElementById("bookingSection").style.display="none";
 document.getElementById("informationSection").style.display="none";
 document.getElementById("homeScreen").style.display="flex";
 setActiveNav("navPrizes");
}

function getMoscowToday(){
 const parts=new Intl.DateTimeFormat("en-CA",{
  timeZone:"Europe/Moscow",
  year:"numeric",month:"2-digit",day:"2-digit"
 }).formatToParts(new Date());

 const values={};
 parts.forEach(part=>values[part.type]=part.value);
 return `${values.year}-${values.month}-${values.day}`;
}

function dateKey(year,month,day){
 return `${year}-${String(month+1).padStart(2,"0")}-${String(day).padStart(2,"0")}`;
}

function formatMonth(date){
 return date.toLocaleDateString("ru-RU",{
  month:"long",year:"numeric"
 });
}

async function loadCalendarDates(){
 const year=calendarMonthDate.getFullYear();
 const month=calendarMonthDate.getMonth();

 const startDate=dateKey(year,month,1);
 const endDate=dateKey(year,month,
  new Date(year,month+1,0).getDate()
 );

 const daysArea=document.getElementById("calendarDays");
 const monthTitle=document.getElementById("calendarMonth");

 monthTitle.textContent=formatMonth(calendarMonthDate);
 daysArea.innerHTML="Загрузка…";

 try{
  const response=await fetch(
   `/api/booking/dates?start_date=${startDate}&end_date=${endDate}`
  );
  const data=await response.json();

  if(!response.ok){
   throw new Error(data.detail||"Не удалось загрузить даты");
  }

  availableBookingDates=new Set(data.dates||[]);
  renderBookingCalendar();
 }catch(error){
  console.error("Calendar:",error);
  daysArea.textContent="Не удалось загрузить календарь. Попробуй обновить страницу.";
 }
}

function renderBookingCalendar(){
 const area=document.getElementById("calendarDays");
 const title=document.getElementById("calendarMonth");

 const year=calendarMonthDate.getFullYear();
 const month=calendarMonthDate.getMonth();
 const firstDay=new Date(year,month,1).getDay();
 const offset=(firstDay+6)%7;
 const daysInMonth=new Date(year,month+1,0).getDate();
 const today=getMoscowToday();

 title.textContent=formatMonth(calendarMonthDate);
 area.innerHTML="";

 for(let i=0;i<offset;i++){
  const empty=document.createElement("span");
  empty.className="calendar-day empty";
  area.appendChild(empty);
 }

 for(let day=1;day<=daysInMonth;day++){
  const key=dateKey(year,month,day);
  const button=document.createElement("button");

  button.type="button";
  button.className="calendar-day";
  button.textContent=day;

  const available=availableBookingDates.has(key);
  const isPast=key<today;

  if(available&&!isPast){
   button.classList.add("available");
   button.title="Есть свободное время";
  }else{
   button.disabled=true;
  }

  if(selectedBookingDate===key){
   button.classList.add("selected");
  }

  button.onclick=()=>{
   if(!available||isPast)return;

   selectedBookingDate=key;
   renderBookingCalendar();
   loadBookingSlots(key);
  };

  area.appendChild(button);
 }

 document.getElementById("calendarPrev").disabled=
  year===Number(today.slice(0,4))&&
  month===Number(today.slice(5,7))-1;

 document.getElementById("calendarNext").disabled=
  year===Number(today.slice(0,4))&&
  month===Number(today.slice(5,7))-1+1;
}

function changeCalendarMonth(direction){
 const today=getMoscowToday();
 const currentMonth=new Date(
  Number(today.slice(0,4)),
  Number(today.slice(5,7))-1,
  1
 );

 const nextMonth=new Date(
  calendarMonthDate.getFullYear(),
  calendarMonthDate.getMonth()+direction,
  1
 );

 if(nextMonth<currentMonth)return;

 calendarMonthDate=nextMonth;
 loadCalendarDates();
}

function initBookingCalendar(){
 const today=getMoscowToday();

 calendarMonthDate=new Date(
  Number(today.slice(0,4)),
  Number(today.slice(5,7))-1,
  1
 );

 document.getElementById("calendarPrev").onclick=()=>{
  changeCalendarMonth(-1);
 };

 document.getElementById("calendarNext").onclick=()=>{
  changeCalendarMonth(1);
 };

 loadCalendarDates();
}


async function loadBookingSlots(date){
 const area=document.getElementById("bookingSlots");
 const status=document.getElementById("bookingStatus");

 selectedBookingSlot=null;
 area.innerHTML="";
 status.textContent="";

 if(!date)return;

 area.textContent="Загружаем свободное время…";

 try{
  const response=await fetch(
   "/api/booking/slots/"+encodeURIComponent(date)
  );

  const data=await response.json();

  if(!response.ok){
   throw new Error(data.detail||"Ошибка загрузки");
  }

  area.innerHTML="";

  if(!data.slots||!data.slots.length){
   area.textContent="На эту дату свободных окон пока нет. Попробуй выбрать другой день 💜";
   return;
  }

  data.slots.forEach(slot=>{
   const button=document.createElement("button");

   const time=new Date(slot.starts_at).toLocaleTimeString("ru-RU",{
    timeZone:"Europe/Moscow",
    hour:"2-digit",
    minute:"2-digit"
   });

   button.textContent=time+" · "+slot.duration_hours+" ч.";

   button.onclick=()=>{
    selectedBookingSlot=slot.id;

    area.querySelectorAll("button").forEach(item=>{
     item.style.opacity=".55";
     item.style.boxShadow="none";
    });

    button.style.opacity="1";
    button.style.boxShadow="0 0 16px #f0d5ff";

    status.textContent="Выбрано время: "+time+" 💜";
   };

   area.appendChild(button);
  });

 }catch(error){
  area.textContent=error.message||"Не удалось загрузить свободное время.";
 }
}

function showBookingNotice(title,message){
 let notice=document.getElementById("bookingToast");
 if(!notice){
  notice=document.createElement("div");
  notice.id="bookingToast";
  notice.className="booking-toast";
  notice.setAttribute("role","alert");
  notice.setAttribute("aria-live","assertive");
  document.body.appendChild(notice);
 }
 notice.innerHTML="<strong>"+title+"</strong>"+message;
 notice.classList.add("show");
 clearTimeout(window.bookingNoticeTimer);
 window.bookingNoticeTimer=setTimeout(()=>notice.classList.remove("show"),3000);
}

async function sendBooking(){
 const status=document.getElementById("bookingStatus");
 if(!tg||!tg.initData){
  status.textContent="Открой приложение через Telegram.";
  return;
 }
 const selected=Array.from(document.querySelectorAll('#bookingServices input[type="checkbox"]:checked'));
 if(!selected.length){
  status.textContent="Сначала выберите услугу.";
  showBookingNotice("Сначала выберите услугу","Отметьте хотя бы одну услугу, чтобы продолжить запись.");
  const servicesBlock=document.getElementById("bookingServices");
  if(servicesBlock){
   servicesBlock.scrollIntoView({behavior:"smooth",block:"center"});
   servicesBlock.style.outline="1px solid rgba(190,140,255,.9)";
   servicesBlock.style.borderRadius="10px";
   setTimeout(()=>{servicesBlock.style.outline="";},1800);
  }
  return;
 }
 if(!selectedBookingSlot){
  status.textContent="Сначала выбери свободное время.";
  showBookingNotice("Выберите время","Чтобы отправить заявку, выберите свободное время в календаре.");
  return;
 }
 const lengthValue=document.getElementById("hairLength").value;
 const thicknessValue=document.getElementById("hairThickness").value;
 const services=selected.map(option=>{
  const treatment=["keratin","cold_restoration","cold"].includes(option.value);
  return {
   service_code:option.value,
   hair_length:treatment&&lengthValue&&Number(lengthValue)>0?Number(lengthValue):null,
   hair_thickness:treatment&&thicknessValue?Number(thicknessValue):null
  };
 });
 status.textContent="Отправляем заявку мастеру…";
 const button=document.getElementById("sendBookingButton");
 button.disabled=true;
 try{
  const response=await fetch("/api/booking/create",{
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({
    init_data:tg.initData,
    slot_id:selectedBookingSlot,
    services:services
   })
  });
  const data=await response.json();
  if(!response.ok)throw new Error(data.detail||"Не удалось отправить заявку");
  status.textContent="Заявка №"+data.appointment_id+" отправлена! Мастер подтвердит запись. 💜";
  selectedBookingSlot=null;
  document.getElementById("bookingSlots").innerHTML="";
  document.querySelectorAll('#bookingServices input[type="checkbox"]').forEach(item=>item.checked=false);
 }catch(error){
  status.textContent=error.message;
 }finally{
  button.disabled=false;
 }
}

document.addEventListener("DOMContentLoaded",()=>{
 loadWheelConfig();
 showPrizes();
});

</script>
<nav class="bottom-nav" id="bottomNav">
 <div class="nav-wave-indicator" id="navWaveIndicator" aria-hidden="true"><span></span></div>
 <button class="active" id="navPrizes" type="button" onclick="showPrizes()">
  <span class="nav-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.2 14.5 8l5.3.8-3.9 3.8.9 5.4-4.8-2.5-4.8 2.5.9-5.4-3.9-3.8L9.5 8 12 3.2Z"/><path d="M4 20h16"/></svg></span>
  <span>Призы</span>
 </button>
 <button id="navBooking" type="button" onclick="openBooking()">
  <span class="nav-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M8 3v4M16 3v4M3 10h18"/><path d="m9 15 2 2 4-4"/></svg></span>
  <span>Запись</span>
 </button>
 <button id="navInformation" type="button" onclick="showInformation()">
  <span class="nav-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5h.01"/></svg></span>
  <span>Информация</span>
 </button>
 <button id="navCabinet" type="button" onclick="openClientCabinet()">
  <span class="nav-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3.5"/><path d="M4.5 21c.5-4.2 3.2-6.5 7.5-6.5s7 2.3 7.5 6.5"/><path d="m18 4 1.2 1.2L21.5 3"/></svg></span>
  <span>Мой профиль</span>
 </button>
</nav>
</body>
</html>