// static/js/geo.js
document.addEventListener('DOMContentLoaded', () => {
  const btn  = document.getElementById("btn-ubicacion");
  const latI = document.getElementById("latitud");
  const lngI = document.getElementById("longitud");
  const chip = document.getElementById("ubicacion-estado");
  const ciudadI = document.getElementById("ciudad"); // opcional oculto

  if (!btn || !latI || !lngI || !chip) return; // si esta página no tiene el bloque, salimos

  async function reverseGeocode(lat, lon){
    try{
      const r = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${lat}&lon=${lon}`, {
        headers: { "Accept-Language":"es" }
      });
      const d = await r.json(); const a = d.address || {};
      return a.city || a.town || a.village || a.municipality || a.state || "Desconocida";
    }catch{ return "Desconocida"; }
  }

  btn.addEventListener('click', async () => {
    if (!navigator.geolocation){
      chip.textContent = "Geolocalización no soportada";
      return;
    }
    chip.textContent = "Buscando…";

    navigator.geolocation.getCurrentPosition(async (pos) => {
      const lat = Number(pos.coords.latitude).toFixed(6);
      const lon = Number(pos.coords.longitude).toFixed(6);

      latI.value = lat;
      lngI.value = lon;

      chip.textContent = "Ubicación lista ✔";
      chip.classList.add("chip-ok");

      if (ciudadI) {
        ciudadI.value = await reverseGeocode(lat, lon);
      }
    }, (err) => {
      console.warn(err);
      chip.textContent = "No se pudo obtener (cargá lat/long manual)";
      chip.classList.remove("chip-ok");
    }, { enableHighAccuracy: true, timeout: 10000 });
  });
});
