// The static class index remains usable when JavaScript or the API is unavailable.
GTA.READY.then(() => {
  const models = GTA.DB.vehicles.vehicles;
  if (!models.length) return;
  const form = document.getElementById("garage-filters");
  const list = document.getElementById("garage-list");
  const featured = [...list.children].map(a=>a.pathname);
  const more = document.getElementById("garage-more");
  const esc = GTA.esc;
  const params = new URLSearchParams(location.search);
  const options = key => [...new Set(models.map(v => v[key]).filter(Boolean))].sort()
    .map(value => `<option>${esc(value)}</option>`).join("");
  form.innerHTML = `<label>Find a vehicle<input type="search" name="q" placeholder="Model or manufacturer"></label>
    <label>Class<select name="class"><option value="">All classes</option>${options("category")}</select></label>
    <label>Collection<select name="set"><option value="">All vehicles</option><option value="base">Base models</option><option value="special">All Standouts</option><option value="extra">Extras</option>${options("collection")}</select></label>
    <label>Sort by<select name="sort"><option value="featured">Atlas picks</option><option value="speed">Highest speed rating</option><option value="acceleration">Best acceleration</option><option value="registration">Lowest registration</option><option value="name">Name A–Z</option></select></label>
    <button type="button" class="btn ghost">Reset</button>`;
  form.hidden = false;
  const controls = [...form.querySelectorAll("[name]")];
  for (const c of controls) if (params.has(c.name)) {
    c.value = params.get(c.name);
    if (c.selectedIndex === -1) c.selectedIndex = 0;
  }
  let limit = 24;
  const norm = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]/g,"");
  function render() {
    const [q,category,set,sort] = controls.map(c=>c.value);
    const matches = models.filter(v => (!category || v.category===category)
      && (!set || (set==="special" ? v.collection : set==="base" ? !v.collection && !v.bonus : set==="extra" ? v.bonus : v.collection===set))
      && norm([v.name,v.manufacturer,v.category,v.collection].join(" ")).includes(norm(q)));
    const order = v => featured.includes(v.profile) ? featured.indexOf(v.profile) : featured.length;
    matches.sort((a,b) => sort==="featured" ? order(a)-order(b) : sort==="name" ? a.name.localeCompare(b.name) :
      sort==="registration" ? (a[sort]??Infinity)-(b[sort]??Infinity) : (b[sort]??-1)-(a[sort]??-1));
    list.innerHTML = matches.slice(0,limit).map(v=>{
      const image = v.profile ? `<img width="506" height="250" loading="lazy" src="/images/garage/${esc(v.id)}.webp" alt="">` : "";
      const metric = sort==="acceleration" ? sort : "speed";
      return `<a class="motor" href="${esc(GTA.vehicleUrl(v))}">${image}<div>
        <small>${esc(v.category)} · ${esc(v.collection || (v.bonus ? "Extra" : "Base model"))}</small>
        <strong>${esc(v.name)}</strong><span>${metric==="speed"?"Speed":"Acceleration"} ${v[metric]!=null?esc(v[metric])+"/10":"—"} · Registration ${v.storageRestricted?"Unavailable":v.registration?"$"+Number(v.registration).toLocaleString("en-US"):"—"}</span></div></a>`;
    }).join("");
    document.getElementById("garage-count").textContent = matches.length ?
      `Showing ${Math.min(limit,matches.length)} of ${matches.length} vehicles` : "No matches. Try another model or reset the filters.";
    more.hidden = matches.length<=limit;
  }
  function apply(){
    limit=24;
    for(const c of controls) c.value ? params.set(c.name,c.value) : params.delete(c.name);
    history.replaceState(null,"",location.pathname+(params.size?"?"+params:"")+location.hash);
    render();
  }
  form.addEventListener("input",apply);
  form.querySelector("button").onclick=()=>{for(const c of controls)c.value=c.options?c.options[0].value:"";apply();};
  more.onclick=()=>{const next=limit;limit+=24;render();list.children[next]?.focus({preventScroll:true});};
  render();
});
