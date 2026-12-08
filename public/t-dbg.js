(function () {
  var d = document.createElement('div');
  d.style.cssText = 'position:fixed;left:0;right:0;bottom:0;max-height:45vh;overflow:auto;background:rgba(0,0,0,.85);color:#0f0;font:11px monospace;z-index:99999;padding:6px;white-space:pre-wrap';
  document.body.appendChild(d);
  function L(s) { d.textContent += s + '\n'; d.scrollTop = 1e9; }
  window.addEventListener('error', function (e) { L('JS ERR ' + e.message); });
  var v = document.querySelector('video');
  L(navigator.userAgent);
  L('start rs=' + v.readyState + ' ns=' + v.networkState + ' err=' + (v.error && v.error.code));
  ['loadstart','loadedmetadata','loadeddata','canplay','play','playing','pause','waiting','stalled','abort','emptied','ended','error'].forEach(function (e) {
    v.addEventListener(e, function () {
      L(e + ' t=' + v.currentTime.toFixed(1) + ' rs=' + v.readyState + ' ns=' + v.networkState + ' muted=' + v.muted + (v.error ? ' ERR code=' + v.error.code + ' ' + v.error.message : ''));
    });
  });
})();
