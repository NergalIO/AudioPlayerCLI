"""Rich UI renderer - pure rendering logic."""

from rich.text import Text
from rich.layout import Layout
from rich.panel import Panel

from ..domain.models import AppState, BrowserItemType


class RichRenderer:
    """Pure renderer that converts AppState to Rich renderables."""
    
    def render_file_browser(self, state: AppState) -> Text:
        """Render file browser panel."""
        text = Text()
        text.append(f"Directory: {state.browser.current_dir}\n", style="bold cyan")
        text.append("─" * 70 + "\n", style="dim")
        
        if not state.browser.items:
            text.append("Directory is empty\n", style="yellow")
        else:
            for i, item in enumerate(state.browser.items):
                if i == state.browser.selected_index:
                    text.append("▶ ", style="green bold")
                    if item.item_type == BrowserItemType.DRIVE:
                        text.append(f"💿 {item.display_name}", style="bold white on magenta")
                    elif item.item_type == BrowserItemType.DIR:
                        text.append(f"📁 {item.display_name}/", style="bold white on blue")
                    else:  # FILE
                        text.append(f"📄 {item.display_name}", style="bold white on blue")
                        if state.playback.loaded_path and state.playback.loaded_path == item.path:
                            text.append(" [NOW PLAYING]", style="green")
                    text.append("\n")
                else:
                    text.append("  ", style="dim")
                    if item.item_type == BrowserItemType.DRIVE:
                        text.append(f"💿 {item.display_name}\n", style="magenta")
                    elif item.item_type == BrowserItemType.DIR:
                        text.append(f"📁 {item.display_name}/\n", style="cyan")
                    else:  # FILE
                        text.append(f"📄 {item.display_name}\n", style="white")
        
        text.append("\n", style="dim")
        text.append("Controls:\n", style="bold")
        text.append("  ↑/↓    - Navigate files/folders\n", style="dim")
        text.append("  Enter  - Open folder/Play file\n", style="dim")
        text.append("  ←      - Go to parent directory\n", style="dim")
        text.append("  Space  - Play/Pause\n", style="dim")
        text.append("  +/-    - Volume up/down\n", style="dim")
        text.append("  Q      - Quit\n", style="dim")
        
        return text
    
    def render_playback_controls(self, state: AppState, sound_duration: float = 0.0) -> Text:
        """Render playback controls panel."""
        text = Text()
        
        # Current file name
        if state.playback.loaded_path:
            filename = state.playback.loaded_path.name
            text.append(f"File: {filename}\n", style="bold white")
        else:
            text.append("No file loaded\n", style="dim")
        
        # Play/Pause button
        if state.playback.is_playing:
            text.append("⏸ ", style="yellow bold")
            text.append("PAUSED" if state.playback.is_paused else "PLAYING", style="green bold")
        else:
            text.append("▶ ", style="green bold")
            text.append("STOPPED", style="dim")
        
        text.append("\n\n")
        
        # Timeline
        duration = sound_duration if sound_duration > 0 else state.playback.duration
        if state.playback.loaded_path and duration > 0:
            elapsed = state.playback.elapsed
            elapsed = min(elapsed, duration)
            
            # Progress bar (50 characters wide)
            progress_width = 50
            progress = int((elapsed / duration) * progress_width) if duration > 0 else 0
            progress = min(progress, progress_width)
            
            text.append("Progress: [", style="dim")
            text.append("█" * progress, style="green")
            text.append("░" * (progress_width - progress), style="dim")
            text.append("]\n", style="dim")
            
            # Time display
            elapsed_min = int(elapsed // 60)
            elapsed_sec = int(elapsed % 60)
            duration_min = int(duration // 60)
            duration_sec = int(duration % 60)
            text.append(
                f"{elapsed_min:02d}:{elapsed_sec:02d} / {duration_min:02d}:{duration_sec:02d}\n",
                style="bold"
            )
        else:
            text.append("Progress: [", style="dim")
            text.append("░" * 50, style="dim")
            text.append("]\n", style="dim")
            text.append("00:00 / 00:00\n", style="dim")
        
        text.append("\n")
        
        # Volume
        volume_width = 30
        volume_bar = int(state.playback.volume * volume_width)
        text.append("Volume: [", style="dim")
        text.append("█" * volume_bar, style="cyan")
        text.append("░" * (volume_width - volume_bar), style="dim")
        text.append(f"] {int(state.playback.volume * 100)}%\n", style="bold")
        
        return text
    
    def create_layout(self) -> Layout:
        """Create the UI layout."""
        layout = Layout()
        layout.split_column(
            Layout(name="browser", ratio=3),
            Layout(name="controls", ratio=1)
        )
        return layout
    
    def update_layout(self, layout: Layout, state: AppState, sound_duration: float = 0.0) -> None:
        """Update UI components in layout."""
        layout["browser"].update(Panel(self.render_file_browser(state), title="File Browser", border_style="blue"))
        layout["controls"].update(Panel(self.render_playback_controls(state, sound_duration), title="Playback Controls", border_style="green"))

