(function () {
  function getGraph(targetId) {
    const container = document.getElementById(targetId);
    if (!container) return null;
    return container.querySelector(".js-plotly-plot") || container;
  }

  function clickResetButton(graph) {
    if (!graph) return false;
    const modebar = graph.parentElement ? graph.parentElement.querySelector(".modebar") : null;
    if (!modebar) return false;

    const titles = [
      "Reset axes",
      "Autoscale",
      "Reset view",
      "Reset views",
      "Reset camera to default",
    ];

    for (const title of titles) {
      const button = modebar.querySelector(`[data-title="${title}"]`);
      if (button) {
        button.click();
        return true;
      }
    }

    return false;
  }

  function parseAxisValue(value) {
    if (typeof value === "number") return value;
    const parsed = Date.parse(value);
    return Number.isNaN(parsed) ? null : parsed;
  }

  function formatAxisValue(original, numericValue) {
    if (typeof original === "number") return numericValue;
    const parsed = Date.parse(original);
    if (Number.isNaN(parsed)) return original;
    return new Date(numericValue).toISOString();
  }

  function zoomAxis(layout, axisName, factor) {
    const axis = layout?.[axisName];
    if (!axis || !axis.range || axis.range.length < 2) return null;

    const start = parseAxisValue(axis.range[0]);
    const end = parseAxisValue(axis.range[1]);
    if (start === null || end === null || start === end) return null;

    const center = (start + end) / 2;
    const halfSpan = ((end - start) / 2) * factor;
    return [
      formatAxisValue(axis.range[0], center - halfSpan),
      formatAxisValue(axis.range[1], center + halfSpan),
    ];
  }

  function zoomGraph(graph, direction) {
    if (!graph || !window.Plotly) return;

    const layout = graph.layout || graph._fullLayout || {};
    const factor = direction === "in" ? 0.8 : 1.25;
    const updates = {};

    Object.keys(layout).forEach((key) => {
      if (!key.startsWith("xaxis") && !key.startsWith("yaxis")) return;
      const range = zoomAxis(layout, key, factor);
      if (!range) return;
      updates[`${key}.range`] = range;
      updates[`${key}.autorange`] = false;
    });

    if (Object.keys(updates).length) {
      window.Plotly.relayout(graph, updates);
    }
  }

  function fallbackReset(graph) {
    if (!graph || !window.Plotly) return;
    const layout = {};
    const graphLayout = graph.layout || {};

    Object.keys(graphLayout).forEach((key) => {
      if (key.startsWith("xaxis")) layout[`${key}.autorange`] = true;
      if (key.startsWith("yaxis")) layout[`${key}.autorange`] = true;
    });

    if (Object.keys(layout).length) {
      window.Plotly.relayout(graph, layout);
    } else {
      window.Plotly.Plots.resize(graph);
    }
  }

  function exportCsv(graph, targetId) {
    if (!graph || !graph.data || !graph.data.length) return;

    const rows = [];
    graph.data.forEach((trace, traceIndex) => {
      const x = trace.x || [];
      const y = trace.y || [];
      const labels = trace.labels || [];
      const values = trace.values || [];

      if (labels.length && values.length) {
        labels.forEach((label, index) => {
          rows.push({
            trace: trace.name || `trace_${traceIndex + 1}`,
            dimension: label,
            value: values[index],
          });
        });
        return;
      }

      const size = Math.max(x.length, y.length);
      for (let index = 0; index < size; index += 1) {
        rows.push({
          trace: trace.name || `trace_${traceIndex + 1}`,
          x: x[index] !== undefined ? x[index] : "",
          y: y[index] !== undefined ? y[index] : "",
        });
      }
    });

    if (!rows.length) return;

    const headers = Object.keys(rows[0]);
    const csv = [
      headers.join(","),
      ...rows.map((row) =>
        headers
          .map((header) => `"${String(row[header] ?? "").replace(/"/g, '""')}"`)
          .join(",")
      ),
    ].join("\n");

    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${targetId}.csv`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  function toggleExpand(button) {
    const panel = button.closest(".dash-panel");
    if (!panel) return;
    panel.classList.toggle("panel-expanded");
    const graph = getGraph(button.dataset.target);
    if (graph && window.Plotly) {
      window.setTimeout(() => window.Plotly.Plots.resize(graph), 80);
    }
  }

  document.addEventListener("click", function (event) {
    const button = event.target.closest(".panel-menu-action");
    if (button) {
      const action = button.dataset.action;
      const targetId = button.dataset.target;
      const graph = getGraph(targetId);

      if (action === "reset") {
        const clicked = clickResetButton(graph);
        if (!clicked) fallbackReset(graph);
      }

      if (action === "zoom-in") {
        zoomGraph(graph, "in");
      }

      if (action === "zoom-out") {
        zoomGraph(graph, "out");
      }

      if (action === "png" && graph && window.Plotly) {
        window.Plotly.downloadImage(graph, {
          format: "png",
          filename: targetId,
          width: 1440,
          height: 900,
        });
      }

      if (action === "csv") {
        exportCsv(graph, targetId);
      }

      if (action === "expand") {
        toggleExpand(button);
      }

      const details = button.closest("details");
      if (details) details.removeAttribute("open");
      return;
    }

    document.querySelectorAll(".panel-menu[open]").forEach((details) => {
      if (!details.contains(event.target)) {
        details.removeAttribute("open");
      }
    });
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    document.querySelectorAll(".dash-panel.panel-expanded").forEach((panel) => {
      panel.classList.remove("panel-expanded");
      const graph = panel.querySelector(".js-plotly-plot");
      if (graph && window.Plotly) {
        window.setTimeout(() => window.Plotly.Plots.resize(graph), 50);
      }
    });
  });
})();
