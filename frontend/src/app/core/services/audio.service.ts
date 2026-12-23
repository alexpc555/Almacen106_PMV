import { Injectable, OnDestroy, signal } from '@angular/core';
import { Capitulo } from '../../models/contenido';
import { RADIO_CONFIG } from '../config/radio.config';

@Injectable({providedIn: 'root'})
export class AudioService implements OnDestroy {
  private audio = new Audio();
  private listeners = new AbortController();
  readonly episodio = signal<Capitulo | null>(null);
  readonly playing = signal(false);
  readonly volume = signal(.8);
  readonly message = signal('Selecciona un capítulo publicado.');
  readonly connecting = signal(false);
  readonly position = signal(0);
  readonly duration = signal(0);
  readonly artist = signal(RADIO_CONFIG.name as string);
  readonly title = signal('Capítulos bajo demanda');
  private requestId = 0;

  constructor() {
    const audio = this.audio;
    audio.preload = 'metadata';
    audio.volume = this.volume();
    const options = {signal: this.listeners.signal};
    audio.addEventListener('playing', () => {
      this.playing.set(true); this.connecting.set(false);
      this.message.set('Reproduciendo capítulo');
      if ('mediaSession' in navigator && 'MediaMetadata' in window) {
        navigator.mediaSession.metadata = new MediaMetadata({title: this.title(), artist: this.artist(), album: RADIO_CONFIG.name});
      }
    }, options);
    audio.addEventListener('pause', () => {
      this.playing.set(false);
      if (this.episodio() && !this.connecting() && !audio.error) this.message.set('Reproducción pausada');
    }, options);
    audio.addEventListener('ended', () => {
      this.playing.set(false); this.connecting.set(false); this.message.set('Reproducción finalizada');
    }, options);
    audio.addEventListener('timeupdate', () => this.position.set(audio.currentTime), options);
    for (const event of ['loadedmetadata','durationchange']) {
      audio.addEventListener(event, () => {
        if (Number.isFinite(audio.duration)) this.duration.set(audio.duration);
      }, options);
    }
    audio.addEventListener('waiting', () => {
      if (!audio.paused) this.message.set('Cargando audio…');
    }, options);
    audio.addEventListener('error', () => {
      this.playing.set(false); this.connecting.set(false); this.message.set('No se pudo cargar el audio.');
    }, options);
  }

  select(episode: Capitulo, play = false): void {
    if (this.episodio()?.id !== episode.id || this.episodio()?.audio !== episode.audio) {
      this.requestId++;
      this.audio.pause();
      this.playing.set(false); this.connecting.set(false);
      this.episodio.set(episode); this.title.set(episode.titulo);
      this.duration.set(episode.duracion_segundos); this.position.set(0);
      this.audio.src = episode.audio;
      this.message.set('Capítulo listo para reproducir');
    }
    if (play && this.audio.paused) void this.toggle();
  }

  async toggle(): Promise<void> {
    if (!this.episodio() || this.connecting()) return;
    if (!this.audio.paused) { this.audio.pause(); return; }
    const id = ++this.requestId;
    this.connecting.set(true); this.message.set('Conectando…');
    try {
      if (this.audio.error) this.audio.load();
      await this.audio.play();
    } catch {
      if (id === this.requestId) {
        this.playing.set(false); this.message.set('No se pudo reproducir. Intenta de nuevo.');
      }
    } finally {
      if (id === this.requestId) this.connecting.set(false);
    }
  }

  setVolume(value: number): void {
    const volume = Math.max(0, Math.min(1, value));
    this.volume.set(volume); this.audio.volume = volume;
  }
  seek(value: number): void {
    if (this.episodio() && Number.isFinite(this.audio.duration)) {
      this.audio.currentTime = Math.max(0, Math.min(this.audio.duration, value));
      this.position.set(this.audio.currentTime);
    }
  }
  ngOnDestroy(): void { this.listeners.abort(); this.audio.pause(); this.audio.removeAttribute('src'); this.audio.load(); }
}
