import { Injectable, inject, signal } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';
import { Capitulo, ArticuloApi, Revista, Programa } from '../../models/contenido';

interface Pagina<T> {count: number; next: string | null; results: T[]}

@Injectable({providedIn: 'root'})
export class ContenidoService {
  private http = inject(HttpClient);
  readonly capitulos = signal<Capitulo[]>([]);
  readonly articulos = signal<ArticuloApi[]>([]);
  readonly revistas = signal<Revista[]>([]);
  readonly programas = signal<Programa[]>([]);
  readonly cargando = signal(true);
  readonly error = signal(false);
  constructor() { void this.cargar(); }

  private async paginados<T>(endpoint: string): Promise<T[]> {
    const data: T[] = [];
    let page = 1;
    while (true) {
      const result = await firstValueFrom(this.http.get<Pagina<T>>('/api/' + endpoint + '/?page=' + page));
      data.push(...result.results);
      if (!result.next) return data;
      page += 1;
    }
  }

  async cargar(): Promise<void> {
    this.cargando.set(true);
    this.error.set(false);
    try {
      const [capitulos, articulos, revistas, programas] = await Promise.all([
        this.paginados<Capitulo>('capitulos'),
        this.paginados<ArticuloApi>('articulos'),
        this.paginados<Revista>('revistas'),
        firstValueFrom(this.http.get<Programa[]>('/api/programacion/')),
      ]);
      this.capitulos.set(capitulos);
      this.articulos.set(articulos);
      this.revistas.set(revistas);
      this.programas.set(programas);
    } catch {
      this.error.set(true);
    } finally {
      this.cargando.set(false);
    }
  }
}
