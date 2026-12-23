// Configuración temporal del prototipo. En una siguiente etapa los datos podrán
// proceder de la API REST de Django sin modificar la presentación.
export const RADIO_CONFIG = {
  name: 'Almacén 106',
  timezone: 'America/Mexico_City',
  spotify: ['2mM5dJnXhh63w2dHJxfihN'],
  youtube: ['a07zAvkLqQw'],
  social: [
    { label: 'Instagram', url: 'https://instagram.com/TU_USUARIO' },
    { label: 'Twitch', url: 'https://twitch.tv/TU_USUARIO' },
    { label: 'TikTok', url: 'https://tiktok.com/@TU_USUARIO' },
    { label: 'YouTube', url: 'https://youtube.com/@TU_USUARIO' },
  ],
} as const;
