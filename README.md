# Jellyfin Theme - Glassmorphism

A sleek and modern **theme for Jellyfin** inspired by the **glassmorphism design trend**. Customize your Jellyfin experience with this visually appealing and user-friendly theme.

This theme is a fork of the original design shared on Reddit: [My custom CSS for Movies/TV show sections](https://www.reddit.com/r/jellyfin/comments/12wpxry/my_custom_css_for_moviestv_show_sections/).

---

## 🎨 Features

- **Glassmorphism Design**: Adds a frosted glass aesthetic to your Jellyfin interface.
- **Responsive and Lightweight**: Designed to work seamlessly across devices.
- **Easy Installation**: Integrates directly into your Jellyfin custom CSS.

---

## 🖼️ Preview

### Elegant Glassmorphism in Action:

![Glassmorphism Screenshot 1](https://github.com/alexyle/jellyfin-theme/blob/main/assets/293199066-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Glassmorphism Screenshot 2](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298104937-fdf4ad37-5cd5-4f94-985f-196143d8daf8.png?raw=true)

![Glassmorphism Screenshot 3](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298105470-024a3f5f-f19d-4ad2-825c-23353e630223.png?raw=true)

![Glassmorphism Screenshot 4](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199066-a7b851a6-303f-4489-a7bc-6362a92e0d0a.png?raw=true)

---

## Feature

### Custom Music Player

![Glassmorphism Screenshot 5](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298192076-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Glassmorphism Screenshot 6](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

### Custom Video Player

![Glassmorphism Video Player](https://github.com/alexyle/jellyfin-theme/blob/main/assets/video-player.png?raw=true)

### Liquid glass

![Liquid Glass Header](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-323f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Liquid Glass Music Player](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199076-a7b851a6-423f-8412-a7bc-6362a92e0d0a.png?raw=true)

![Liquid Glass Video Player](https://github.com/alexyle/jellyfin-theme/blob/main/assets/liquid-glass-video-player.png?raw=true)

![Liquid Glass Menus](https://github.com/alexyle/jellyfin-theme/blob/main/assets/liquid-glass-menu.png?raw=true)

### Backdrop support

![Glassmorphism Screenshot 9](https://github.com/alexyle/jellyfin-theme/blob/main/assets/298199066-a7b851a6-303f-8412-a7bc-6362a92e0d0a.png?raw=true)

---


## 📥 Installation Guide

Follow these simple steps to apply the Glassmorphism theme to your Jellyfin instance:

1. Open your Jellyfin dashboard.
2. Navigate to `Dashboard > Branding > Custom CSS`.
3. Paste the following CSS import link:

   ```css
   @import 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/theme.min.css';
    ```

   with liquid glass (full refraction on Chromium-based browsers; automatic frosted-glass fallback on Safari and Firefox)

   ```css
   @import 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/liquid-glass.min.css';
   ```

---

## 🎛️ Customization

Override any CSS custom property from [`glassmorphism/tokens.css`](./glassmorphism/tokens.css) (and `--jf-liquid-bg` / `--jf-liquid-bg-menu` from [`glassmorphism/liquid-glass.css`](./glassmorphism/liquid-glass.css) when using Liquid Glass) inside `:root` right **after** the `@import`:

```css
@import 'https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/theme.min.css';

:root {
  /* Accent & canvas (RGB triplets) */
  --jf-prim-primary-main: 168, 85, 247;
  --jf-prim-canvas: 12, 13, 18;
  --jf-prim-surface: 28, 30, 38;

  /* Glass opacity & blur */
  --jf-glass-opacity-card: 0.68;
  --jf-blur-amount-sm: 14px;
  --jf-blur-amount-lg: 24px;

  /* Cards */
  --jf-card-borderRadius: 0.9rem;
  --jf-card-hover-lift: -6px;

  /* Detail Play button */
  --jf-play-btn-bg: rgb(var(--jf-prim-primary-main));
  --jf-play-btn-color: #ffffff;

  /* Music player disc & AlphaPicker */
  --jf-music-disc-spin-duration: 8s;
  --jf-music-disc-hole-size: 19%;
  --jf-alphapicker-width: 2.75rem;
}
```


