export interface Capitulo {
  id: number; titulo: string; slug: string; descripcion: string;
  fecha_emision: string; audio: string; portada: string | null; duracion_segundos: number;
}
export interface ArticuloApi {
  id: number; titulo: string; slug: string; etiqueta: string; texto: string;
  portada: string | null; estilo: string; revista_id: number | null;
}
export interface Revista {
  id: number; titulo: string; slug: string; mes: number; anio: number;
  descripcion: string; portada: string | null; articulos: ArticuloApi[];
}
export interface Programa {
  id: number; titulo: string; dia: number; inicio: string; fin: string; descripcion: string;
}
