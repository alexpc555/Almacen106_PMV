import { ChangeDetectionStrategy, Component, computed, effect, inject, signal } from '@angular/core';
import { ContenidoService } from '../../core/services/contenido.service';
import { AudioService } from '../../core/services/audio.service';
@Component({
  selector:'app-novedades', standalone:true, templateUrl:'./novedades.component.html',
  changeDetection:ChangeDetectionStrategy.OnPush,
})
export class NovedadesComponent {
  readonly data = inject(ContenidoService);
  readonly audio = inject(AudioService);
  readonly search = signal('');
  readonly latest = computed(() => this.data.capitulos()[0]);
  readonly filtered = computed(() => this.data.capitulos().filter(e => e.titulo.toLowerCase().includes(this.search().toLowerCase())));
  constructor() {
    effect(() => { const latest = this.latest(); if (latest && !this.audio.episodio()) this.audio.select(latest); });
  }
  time(seconds: number): string { return Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2,'0'); }
}
