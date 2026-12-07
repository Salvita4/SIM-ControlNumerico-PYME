export type CeldaTabla = string | number | boolean | null | undefined;

export interface TablaExportable {
  nombre: string;
  encabezados: string[];
  filas: CeldaTabla[][];
}

const textoCelda = (valor: CeldaTabla) => {
  if (valor === null || valor === undefined) return "";
  return String(valor).replaceAll("\t", " ").replaceAll("\r", " ").replaceAll("\n", " ");
};

export async function copiarTabla(tabla: TablaExportable): Promise<void> {
  const contenido = [tabla.encabezados, ...tabla.filas]
    .map((fila) => fila.map(textoCelda).join("\t"))
    .join("\n");

  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(contenido);
      return;
    } catch {
      // En HTTP o con permisos restringidos se usa el mecanismo clásico.
    }
  }

  const area = document.createElement("textarea");
  area.value = contenido;
  area.style.position = "fixed";
  area.style.opacity = "0";
  document.body.appendChild(area);
  area.select();
  document.execCommand("copy");
  area.remove();
}

export async function exportarExcel(
  nombreArchivo: string,
  tablas: TablaExportable[],
): Promise<void> {
  const { default: ExcelJS } = await import("exceljs");
  const libro = new ExcelJS.Workbook();
  libro.creator = "Simulador de tornos CNC";
  libro.created = new Date();

  for (const tabla of tablas) {
    const hoja = libro.addWorksheet(tabla.nombre.slice(0, 31));
    hoja.addRow(tabla.encabezados);
    for (const fila of tabla.filas) hoja.addRow(fila.map((valor) => valor ?? ""));

    const encabezado = hoja.getRow(1);
    encabezado.font = { bold: true, color: { argb: "FFFFF0F3" } };
    encabezado.fill = {
      type: "pattern",
      pattern: "solid",
      fgColor: { argb: "FF800F2F" },
    };
    encabezado.alignment = { vertical: "middle", horizontal: "center" };
    hoja.views = [{ state: "frozen", ySplit: 1 }];
    hoja.autoFilter = { from: { row: 1, column: 1 }, to: { row: 1, column: tabla.encabezados.length } };

    tabla.encabezados.forEach((titulo, indice) => {
      const columna = hoja.getColumn(indice + 1);
      let ancho = titulo.length;
      for (const valor of columna.values.slice(1)) ancho = Math.max(ancho, textoCelda(valor as CeldaTabla).length);
      columna.width = Math.min(Math.max(ancho + 2, 10), 35);
    });
  }

  const contenido = await libro.xlsx.writeBuffer();
  const blob = new Blob([contenido], {
    type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  });
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(blob);
  enlace.download = nombreArchivo.endsWith(".xlsx") ? nombreArchivo : `${nombreArchivo}.xlsx`;
  enlace.click();
  window.setTimeout(() => URL.revokeObjectURL(enlace.href), 0);
}
