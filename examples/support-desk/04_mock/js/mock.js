// 架空の例：文字の大きさの切り替え（FR-009）。選んだ大きさは、画面をまたいで残す
(function(){
  var sizes={s:"14px",m:"16px",l:"20px"};
  function apply(k){document.documentElement.style.setProperty("--fs",sizes[k]);try{localStorage.setItem("fs",k)}catch(e){}}
  var k=null;try{k=localStorage.getItem("fs")}catch(e){}
  apply(k&&sizes[k]?k:"m");
  document.addEventListener("click",function(e){var b=e.target.closest("[data-size]");if(b)apply(b.dataset.size)});
})();
