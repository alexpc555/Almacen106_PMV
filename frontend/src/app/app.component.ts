import { ChangeDetectionStrategy, Component } from '@angular/core';
import { HeaderComponent } from './components/header/header.component';
import { PlayerComponent } from './components/player/player.component';
import { NovedadesComponent } from './components/novedades/novedades.component';
import { ProgramacionComponent } from './components/programacion/programacion.component';
import { RadiotecaComponent } from './components/radioteca/radioteca.component';
import { ArticulosComponent } from './components/articulos/articulos.component';
import { LiveSessionComponent } from './components/live-session/live-session.component';
import { RevistasComponent } from './components/revistas/revistas.component';
import { FooterComponent } from './components/footer/footer.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    HeaderComponent, PlayerComponent, NovedadesComponent, ProgramacionComponent,
    RadiotecaComponent, ArticulosComponent, LiveSessionComponent, FooterComponent, RevistasComponent,
  ],
  templateUrl: './app.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class AppComponent {}
