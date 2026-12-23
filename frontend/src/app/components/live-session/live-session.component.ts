import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RADIO_CONFIG } from '../../core/config/radio.config';

@Component({
  selector: 'app-live-session',
  standalone: true,
  templateUrl: './live-session.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class LiveSessionComponent {
  readonly videos = RADIO_CONFIG.youtube.filter(id => /^[a-zA-Z0-9_-]{11}$/.test(id)).map(id => ({
    id, link: 'https://www.youtube.com/watch?v=' + id,
    image: 'https://img.youtube.com/vi/' + id + '/hqdefault.jpg',
  }));
}
