const state = {
    filters: {
        category: "All",
        gender: "All",
        age_group: "All",
        price_tier: "All",
        start_date: "",
        end_date: "",
    },
    bounds: { min_date: "", max_date: "" },
    latestData: null,
};

const fmtCurrency = (v) =>
    "$" + Number(v || 0).toLocaleString("en-US", { maximumFractionDigits: 0 });

const fmtNumber = (v) => Number(v || 0).toLocaleString("en-US");

const tooltip = document.getElementById("tooltip");

function showTooltip(evt, text) {
    tooltip.textContent = text;
    tooltip.classList.remove("hidden");
    tooltip.style.left = evt.clientX + 12 + "px";
    tooltip.style.top = evt.clientY - 28 + "px";
}

function hideTooltip() {
    tooltip.classList.add("hidden");
}

function setupCanvas(canvas, height) {
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.parentElement.clientWidth || 500;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    canvas.style.width = width + "px";
    canvas.style.height = height + "px";
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, width, height);
    return { ctx, width, height };
}

function attachBarHover(canvas, hitBoxes) {
    canvas.onmousemove = (e) => {
        const rect = canvas.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const hit = hitBoxes.find(
            (b) => x >= b.x && x <= b.x + b.w && y >= b.y && y <= b.y + b.h
        );
        if (hit) showTooltip(e, hit.label);
        else hideTooltip();
    };
    canvas.onmouseleave = hideTooltip;
}

function drawMonthlyChart(data) {
    const canvas = document.getElementById("chart-monthly");
    const { ctx, width, height } = setupCanvas(canvas, 260);
    if (!data.length) return;

    const pad = { top: 20, right: 20, bottom: 44, left: 58 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;
    const maxRev = Math.max(...data.map((d) => d.revenue), 1) * 1.12;

    ctx.strokeStyle = "#E2E8F0";
    ctx.fillStyle = "#64748B";
    ctx.font = "11px sans-serif";
    for (let i = 0; i <= 4; i++) {
        const y = pad.top + (ch * i) / 4;
        const val = maxRev * (1 - i / 4);
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(width - pad.right, y);
        ctx.stroke();
        ctx.textAlign = "right";
        ctx.fillText("$" + Math.round(val / 1000) + "k", pad.left - 8, y + 4);
    }

    const slot = cw / data.length;
    const bw = Math.max(8, slot * 0.6);
    const hitBoxes = [];

    data.forEach((d, idx) => {
        const bh = (d.revenue / maxRev) * ch;
        const x = pad.left + idx * slot + (slot - bw) / 2;
        const y = pad.top + ch - bh;
        ctx.fillStyle = d.year_month === "2024-01" ? "#94A3B8" : "#1E3A8A";
        ctx.fillRect(x, y, bw, bh);

        const mom =
            d.mom_growth_pct === null || d.mom_growth_pct === undefined
                ? ""
                : ` | MoM: ${d.mom_growth_pct >= 0 ? "+" : ""}${d.mom_growth_pct}%`;
        hitBoxes.push({
            x,
            y,
            w: bw,
            h: bh,
            label: `${d.year_month}: ${fmtCurrency(d.revenue)} (${d.orders} orders${mom})`,
        });

        ctx.save();
        ctx.translate(x + bw / 2, pad.top + ch + 12);
        ctx.rotate(-0.45);
        ctx.fillStyle = "#475569";
        ctx.textAlign = "right";
        ctx.fillText(d.year_month, 0, 0);
        ctx.restore();
    });

    attachBarHover(canvas, hitBoxes);
}

function drawCategoryChart(categories, tiers) {
    const canvas = document.getElementById("chart-category");
    const { ctx, width, height } = setupCanvas(canvas, 260);
    if (!categories.length) return;

    const palette = {
        Electronics: "#1E3A8A",
        Clothing: "#0EA5E9",
        Beauty: "#F59E0B",
        Premium: "#10B981",
        Standard: "#64748B",
    };

    const rows = [
        ...categories.map((c) => ({
            name: c.product_category,
            revenue: c.revenue,
            orders: c.orders,
            color: palette[c.product_category] || "#1E3A8A",
        })),
        ...tiers.map((t) => ({
            name: `Tier: ${t.price_tier}`,
            revenue: t.revenue,
            orders: t.orders,
            color: palette[t.price_tier] || "#64748B",
        })),
    ];

    const pad = { top: 14, right: 86, bottom: 16, left: 112 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;
    const maxRev = Math.max(...rows.map((r) => r.revenue), 1);
    const slot = ch / rows.length;
    const bh = Math.min(26, slot * 0.62);
    const hitBoxes = [];

    rows.forEach((r, idx) => {
        const bw = (r.revenue / maxRev) * cw;
        const y = pad.top + idx * slot + (slot - bh) / 2;
        ctx.fillStyle = r.color;
        ctx.fillRect(pad.left, y, bw, bh);

        ctx.fillStyle = "#0F172A";
        ctx.font = "12px sans-serif";
        ctx.textAlign = "right";
        ctx.fillText(r.name, pad.left - 10, y + bh / 2 + 4);

        ctx.textAlign = "left";
        ctx.fillStyle = "#334155";
        ctx.fillText(fmtCurrency(r.revenue), pad.left + bw + 8, y + bh / 2 + 4);

        hitBoxes.push({
            x: pad.left,
            y,
            w: bw,
            h: bh,
            label: `${r.name}: ${fmtCurrency(r.revenue)} (${r.orders} orders)`,
        });
    });

    attachBarHover(canvas, hitBoxes);
}

function drawDemographicChart(demoData) {
    const canvas = document.getElementById("chart-demo");
    const { ctx, width, height } = setupCanvas(canvas, 240);
    if (!demoData.length) return;

    const ageOrder = ["18-25", "26-35", "36-45", "46-55", "56+"].filter((ag) =>
        demoData.some((d) => d.age_group === ag)
    );
    const lookup = {};
    demoData.forEach((d) => {
        lookup[`${d.age_group}|${d.gender}`] = d;
    });

    const pad = { top: 26, right: 20, bottom: 36, left: 58 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;
    const maxRev = Math.max(...demoData.map((d) => d.revenue), 1) * 1.15;

    ctx.font = "11px sans-serif";
    ctx.fillStyle = "#0EA5E9";
    ctx.fillRect(pad.left, 6, 12, 10);
    ctx.fillStyle = "#334155";
    ctx.textAlign = "left";
    ctx.fillText("Female", pad.left + 16, 15);
    ctx.fillStyle = "#1E3A8A";
    ctx.fillRect(pad.left + 72, 6, 12, 10);
    ctx.fillStyle = "#334155";
    ctx.fillText("Male", pad.left + 88, 15);

    const slot = cw / Math.max(ageOrder.length, 1);
    const bw = Math.min(26, slot * 0.34);
    const hitBoxes = [];

    ageOrder.forEach((ag, idx) => {
        const cx = pad.left + idx * slot + slot / 2;
        const f = lookup[`${ag}|Female`] || { revenue: 0, orders: 0 };
        const m = lookup[`${ag}|Male`] || { revenue: 0, orders: 0 };

        [
            { gender: "Female", data: f, x: cx - bw - 2, color: "#0EA5E9" },
            { gender: "Male", data: m, x: cx + 2, color: "#1E3A8A" },
        ].forEach((bar) => {
            const bh = (bar.data.revenue / maxRev) * ch;
            const y = pad.top + ch - bh;
            ctx.fillStyle = bar.color;
            ctx.fillRect(bar.x, y, bw, bh);
            hitBoxes.push({
                x: bar.x,
                y,
                w: bw,
                h: bh,
                label: `${ag} (${bar.gender}): ${fmtCurrency(bar.data.revenue)} (${bar.data.orders} orders)`,
            });
        });

        ctx.fillStyle = "#475569";
        ctx.textAlign = "center";
        ctx.fillText(ag, cx, pad.top + ch + 18);
    });

    attachBarHover(canvas, hitBoxes);
}

function drawDowChart(dowData) {
    const canvas = document.getElementById("chart-dow");
    const { ctx, width, height } = setupCanvas(canvas, 240);
    if (!dowData.length) return;

    const pad = { top: 20, right: 20, bottom: 36, left: 58 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;
    const maxRev = Math.max(...dowData.map((d) => d.revenue), 1) * 1.15;
    const slot = cw / dowData.length;
    const bw = Math.min(42, slot * 0.6);
    const hitBoxes = [];

    ctx.font = "11px sans-serif";
    dowData.forEach((d, idx) => {
        const bh = (d.revenue / maxRev) * ch;
        const x = pad.left + idx * slot + (slot - bw) / 2;
        const y = pad.top + ch - bh;
        ctx.fillStyle = d.is_weekend ? "#F59E0B" : "#1E3A8A";
        ctx.fillRect(x, y, bw, bh);

        ctx.fillStyle = "#475569";
        ctx.textAlign = "center";
        ctx.fillText(d.day_name.slice(0, 3), x + bw / 2, pad.top + ch + 18);

        hitBoxes.push({
            x,
            y,
            w: bw,
            h: bh,
            label: `${d.day_name}: ${fmtCurrency(d.revenue)} (${d.orders} orders)`,
        });
    });

    attachBarHover(canvas, hitBoxes);
}

function drawSeasonChart(seasonData) {
    const canvas = document.getElementById("chart-season");
    const { ctx, width, height } = setupCanvas(canvas, 240);
    if (!seasonData.length) return;

    const colors = {
        Winter: "#1E3A8A",
        Spring: "#10B981",
        Summer: "#F59E0B",
        Fall: "#0EA5E9",
    };

    const pad = { top: 20, right: 20, bottom: 36, left: 58 };
    const cw = width - pad.left - pad.right;
    const ch = height - pad.top - pad.bottom;
    const maxRev = Math.max(...seasonData.map((d) => d.revenue), 1) * 1.15;
    const slot = cw / seasonData.length;
    const bw = Math.min(54, slot * 0.58);
    const hitBoxes = [];

    ctx.font = "11px sans-serif";
    seasonData.forEach((d, idx) => {
        const bh = (d.revenue / maxRev) * ch;
        const x = pad.left + idx * slot + (slot - bw) / 2;
        const y = pad.top + ch - bh;
        ctx.fillStyle = colors[d.season] || "#1E3A8A";
        ctx.fillRect(x, y, bw, bh);

        ctx.fillStyle = "#0F172A";
        ctx.textAlign = "center";
        ctx.fillText("$" + Math.round(d.revenue / 1000) + "k", x + bw / 2, y - 5);

        ctx.fillStyle = "#475569";
        ctx.fillText(d.season, x + bw / 2, pad.top + ch + 18);

        hitBoxes.push({
            x,
            y,
            w: bw,
            h: bh,
            label: `${d.season}: ${fmtCurrency(d.revenue)} (${d.orders} orders | AOV ${fmtCurrency(d.aov)})`,
        });
    });

    attachBarHover(canvas, hitBoxes);
}

function renderInsights(data) {
    const el = document.getElementById("insights-grid");
    const totalRev = data.headline.total_revenue || 0;
    if (!totalRev) {
        el.innerHTML =
            '<div class="insight-item"><span class="insight-title">No Data</span><span class="insight-body">Adjust filters to inspect insights.</span></div>';
        return;
    }

    const topCat = data.by_category[0];
    const prem = data.by_price_tier.find((t) => t.price_tier === "Premium");
    const topDemo = [...data.by_demographic].sort((a, b) => b.revenue - a.revenue)[0];
    const fullMonths = data.monthly_trend.filter((m) => m.year_month !== "2024-01");
    const peakMonth = [...fullMonths].sort((a, b) => b.revenue - a.revenue)[0];
    const topDow = [...data.by_day_of_week].sort((a, b) => b.revenue - a.revenue)[0];

    const cards = [
        topCat && {
            title: "Leading Category",
            body: `${topCat.product_category} leads at ${fmtCurrency(topCat.revenue)} (${((topCat.revenue / totalRev) * 100).toFixed(1)}% share, AOV ${fmtCurrency(topCat.aov)}).`,
        },
        prem && {
            title: "Pareto Price Tier",
            body: `Premium items drive ${((prem.revenue / totalRev) * 100).toFixed(1)}% of revenue (${fmtCurrency(prem.revenue)}) from ${prem.orders} orders.`,
        },
        topDemo && {
            title: "Top Demographic",
            body: `${topDemo.gender} ${topDemo.age_group} generates ${fmtCurrency(topDemo.revenue)} across ${topDemo.orders} orders.`,
        },
        peakMonth && {
            title: "Peak Full Month & Day",
            body: `${peakMonth.year_month} (${fmtCurrency(peakMonth.revenue)}) & ${topDow ? topDow.day_name : "-"} (${topDow ? fmtCurrency(topDow.revenue) : "-"}) peak.`,
        },
    ].filter(Boolean);

    el.innerHTML = cards
        .map(
            (c) =>
                `<div class="insight-item"><span class="insight-title">${c.title}</span><span class="insight-body">${c.body}</span></div>`
        )
        .join("");
}

function renderTable(rows) {
    const tbody = document.getElementById("tx-tbody");
    document.getElementById("table-count").textContent = `Showing ${rows.length} most recent matching rows`;
    if (!rows.length) {
        tbody.innerHTML =
            '<tr><td colspan="10" style="text-align:center;color:#64748B;">No transactions match current filters.</td></tr>';
        return;
    }

    tbody.innerHTML = rows
        .map(
            (r) => `
        <tr>
            <td>#${r.transaction_id}</td>
            <td>${r.transaction_date}</td>
            <td>${r.customer_id}</td>
            <td>${r.gender}</td>
            <td>${r.age} (${r.age_group})</td>
            <td>${r.product_category}</td>
            <td><span class="pill ${r.price_tier === "Premium" ? "pill-premium" : "pill-standard"}">${r.price_tier}</span></td>
            <td class="num">${r.quantity}</td>
            <td class="num">${fmtCurrency(r.unit_price)}</td>
            <td class="num"><strong>${fmtCurrency(r.total_amount)}</strong></td>
        </tr>`
        )
        .join("");
}

function buildQueryParams() {
    const qs = new URLSearchParams();
    Object.entries(state.filters).forEach(([k, v]) => {
        if (v && v !== "All") qs.set(k, v);
    });
    return qs.toString();
}

async function refreshAnalytics() {
    const qs = buildQueryParams();
    const res = await fetch(`/api/analytics?${qs}`);
    const data = await res.json();
    state.latestData = data;

    document.getElementById("kpi-revenue").textContent = fmtCurrency(data.headline.total_revenue);
    document.getElementById("kpi-orders").textContent = fmtNumber(data.headline.total_orders);
    document.getElementById("kpi-aov").textContent = fmtCurrency(data.headline.avg_order_value);
    document.getElementById("kpi-units").textContent = fmtNumber(data.headline.total_units);
    document.getElementById("kpi-basket").textContent = `Avg basket: ${data.headline.avg_basket_size} units`;

    renderInsights(data);
    drawMonthlyChart(data.monthly_trend);
    drawCategoryChart(data.by_category, data.by_price_tier);
    drawDemographicChart(data.by_demographic);
    drawDowChart(data.by_day_of_week);
    drawSeasonChart(data.by_season || []);
    renderTable(data.transactions);
}

async function initDashboard() {
    const res = await fetch("/api/filters");
    const meta = await res.json();

    const fillSelect = (id, items, defaultLabel) => {
        const el = document.getElementById(id);
        el.innerHTML =
            `<option value="All">${defaultLabel}</option>` +
            items.map((x) => `<option value="${x}">${x}</option>`).join("");
    };

    fillSelect("filter-category", meta.categories, "All Categories");
    fillSelect("filter-gender", meta.genders, "All Genders");
    fillSelect("filter-age", meta.age_groups, "All Age Groups");
    fillSelect("filter-tier", meta.price_tiers, "All Price Tiers");

    state.bounds = { min_date: meta.min_date, max_date: meta.max_date };
    state.filters.start_date = meta.min_date;
    state.filters.end_date = meta.max_date;

    const startEl = document.getElementById("filter-start");
    const endEl = document.getElementById("filter-end");
    startEl.value = meta.min_date;
    endEl.value = meta.max_date;

    const bind = (id, key) => {
        document.getElementById(id).addEventListener("change", (e) => {
            state.filters[key] = e.target.value;
            refreshAnalytics();
        });
    };

    bind("filter-category", "category");
    bind("filter-gender", "gender");
    bind("filter-age", "age_group");
    bind("filter-tier", "price_tier");
    bind("filter-start", "start_date");
    bind("filter-end", "end_date");

    document.getElementById("reset-btn").addEventListener("click", () => {
        state.filters = {
            category: "All",
            gender: "All",
            age_group: "All",
            price_tier: "All",
            start_date: state.bounds.min_date,
            end_date: state.bounds.max_date,
        };
        document.getElementById("filter-category").value = "All";
        document.getElementById("filter-gender").value = "All";
        document.getElementById("filter-age").value = "All";
        document.getElementById("filter-tier").value = "All";
        startEl.value = state.bounds.min_date;
        endEl.value = state.bounds.max_date;
        refreshAnalytics();
    });

    document.getElementById("export-btn").addEventListener("click", () => {
        window.location.href = `/api/export?${buildQueryParams()}`;
    });

    window.addEventListener("resize", () => {
        if (state.latestData) {
            drawMonthlyChart(state.latestData.monthly_trend);
            drawCategoryChart(state.latestData.by_category, state.latestData.by_price_tier);
            drawDemographicChart(state.latestData.by_demographic);
            drawDowChart(state.latestData.by_day_of_week);
            drawSeasonChart(state.latestData.by_season || []);
        }
    });

    await refreshAnalytics();
}

initDashboard();
