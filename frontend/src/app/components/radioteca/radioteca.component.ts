import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { DomSanitizer } from '@angular/platform-browser';
import { RADIO_CONFIG } from '../../core/config/radio.config';

@Component({
  selector: 'app-radioteca',
  standalone: true,
  templateUrl: './radioteca.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class RadiotecaComponent {
  private readonly sanitizer = inject(DomSanitizer);
  // Solo se admiten IDs alfanuméricos de playlists y un origen fijo de Spotify.
  readonly playlists = RADIO_CONFIG.spotify.filter(id => /^[a-zA-Z0-9]+$/.test(id)).map(id => ({
    id,
    link: 'https://open.spotify.com/playlist/' + id,
    embed: this.sanitizer.bypassSecurityTrustResourceUrl('https://open.spotify.com/embed/playlist/' + id),
  }));
}
