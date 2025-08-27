"""
Barcode scanner input handling for Shop POS system.
Handles rapid keyboard input from barcode scanners with Enter termination.
"""
import tkinter as tk
import time
import threading
from typing import Callable, Optional, List
import logging
from core.config import BARCODE_INPUT_TIMEOUT, BARCODE_MIN_LENGTH, BARCODE_MAX_LENGTH

logger = logging.getLogger(__name__)


class BarcodeScanner:
    """
    Handles barcode scanner input with buffering and validation.
    Works with USB HID barcode scanners that emulate keyboard input.
    """
    
    def __init__(self):
        self.buffer: str = ""
        self.last_input_time: float = 0
        self.is_scanning: bool = False
        self.scan_callback: Optional[Callable[[str], None]] = None
        self.timeout_timer: Optional[threading.Timer] = None
        
    def set_scan_callback(self, callback: Callable[[str], None]):
        """Set the callback function to be called when a barcode is scanned."""
        self.scan_callback = callback
    
    def handle_key_input(self, char: str) -> bool:
        """
        Handle individual character input from barcode scanner.
        Returns True if the input was handled (part of barcode scan).
        """
        current_time = time.time()
        
        # Check if this is start of new scan or continuation
        if current_time - self.last_input_time > BARCODE_INPUT_TIMEOUT:
            # Reset buffer for new scan
            self.buffer = ""
            self.is_scanning = False
        
        # Handle Enter key (scan termination)
        if char == '\r' or char == '\n':
            return self._handle_scan_complete()
        
        # Handle printable characters
        if char.isprintable() and not char.isspace():
            self.buffer += char
            self.last_input_time = current_time
            
            # Start scanning mode on first character
            if not self.is_scanning:
                self.is_scanning = True
                logger.debug("Started barcode scan")
            
            # Reset timeout timer
            if self.timeout_timer:
                self.timeout_timer.cancel()
            
            self.timeout_timer = threading.Timer(
                BARCODE_INPUT_TIMEOUT * 2, 
                self._handle_timeout
            )
            self.timeout_timer.start()
            
            # Check for maximum length
            if len(self.buffer) > BARCODE_MAX_LENGTH:
                logger.warning(f"Barcode buffer exceeded maximum length: {len(self.buffer)}")
                self._reset_buffer()
                return False
            
            return self.is_scanning
        
        return False
    
    def _handle_scan_complete(self) -> bool:
        """Handle completion of barcode scan."""
        if self.timeout_timer:
            self.timeout_timer.cancel()
            self.timeout_timer = None
        
        barcode = self.buffer.strip()
        self._reset_buffer()
        
        # Validate barcode length
        if len(barcode) < BARCODE_MIN_LENGTH:
            logger.debug(f"Barcode too short: {barcode} (length: {len(barcode)})")
            return False
        
        # Call callback if set
        if self.scan_callback:
            logger.info(f"Barcode scanned: {barcode}")
            try:
                self.scan_callback(barcode)
            except Exception as e:
                logger.error(f"Error in scan callback: {e}")
        
        return True
    
    def _handle_timeout(self):
        """Handle scan timeout (incomplete scan)."""
        if self.buffer:
            logger.debug(f"Barcode scan timeout with buffer: {self.buffer}")
        self._reset_buffer()
    
    def _reset_buffer(self):
        """Reset the scan buffer and state."""
        self.buffer = ""
        self.is_scanning = False
        self.last_input_time = 0
        
        if self.timeout_timer:
            self.timeout_timer.cancel()
            self.timeout_timer = None
    
    def is_scanning_active(self) -> bool:
        """Check if currently in the middle of a barcode scan."""
        return self.is_scanning and time.time() - self.last_input_time < BARCODE_INPUT_TIMEOUT


class ScannerEntry(tk.Entry):
    """
    Enhanced Entry widget that automatically handles barcode scanner input.
    Integrates with BarcodeScanner for seamless scanning experience.
    """
    
    def __init__(self, parent, scanner: BarcodeScanner, auto_clear: bool = True, **kwargs):
        super().__init__(parent, **kwargs)
        
        self.scanner = scanner
        self.auto_clear = auto_clear
        self.manual_input = False
        
        # Bind key events
        self.bind('<KeyPress>', self._on_key_press)
        self.bind('<FocusIn>', self._on_focus_in)
        self.bind('<FocusOut>', self._on_focus_out)
        
        # Set scanner callback
        self.scanner.set_scan_callback(self._on_barcode_scanned)
    
    def _on_key_press(self, event):
        """Handle key press events."""
        # Check if this is likely scanner input
        if event.char and self.scanner.handle_key_input(event.char):
            # This is scanner input, prevent normal processing
            if event.char != '\r' and event.char != '\n':
                return "break"
        else:
            # This is manual input
            self.manual_input = True
    
    def _on_focus_in(self, event):
        """Handle focus in event."""
        logger.debug("Scanner entry focused")
        self.manual_input = False
    
    def _on_focus_out(self, event):
        """Handle focus out event."""
        logger.debug("Scanner entry lost focus")
        # Reset scanner buffer if focus is lost
        self.scanner._reset_buffer()
    
    def _on_barcode_scanned(self, barcode: str):
        """Handle scanned barcode."""
        if self.winfo_exists() and self == self.focus_get():
            # Clear entry if auto-clear is enabled
            if self.auto_clear:
                self.delete(0, tk.END)
            
            # Insert scanned barcode
            self.insert(0, barcode)
            
            # Trigger Enter key event to simulate user pressing Enter
            self.event_generate('<Return>')
            
            logger.debug(f"Barcode inserted into entry: {barcode}")
    
    def get_barcode(self) -> str:
        """Get the current barcode value."""
        return self.get().strip()
    
    def clear_barcode(self):
        """Clear the barcode entry."""
        self.delete(0, tk.END)
        self.manual_input = False
    
    def set_barcode(self, barcode: str):
        """Set barcode value programmatically."""
        self.delete(0, tk.END)
        self.insert(0, barcode)
        self.manual_input = False


class ScannerManager:
    """
    Global scanner manager for coordinating scanner input across the application.
    Ensures only one scanner instance is active at a time.
    """
    
    _instance: Optional['ScannerManager'] = None
    _scanner: Optional[BarcodeScanner] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._scanner = BarcodeScanner()
        return cls._instance
    
    @classmethod
    def get_scanner(cls) -> BarcodeScanner:
        """Get the global scanner instance."""
        if cls._scanner is None:
            cls._scanner = BarcodeScanner()
        return cls._scanner
    
    @classmethod
    def create_scanner_entry(cls, parent, auto_clear: bool = True, **kwargs) -> ScannerEntry:
        """Create a scanner-enabled entry widget."""
        scanner = cls.get_scanner()
        return ScannerEntry(parent, scanner, auto_clear, **kwargs)


# Global scanner instance for easy access
scanner_manager = ScannerManager()
global_scanner = scanner_manager.get_scanner()


def create_scanner_entry(parent, auto_clear: bool = True, **kwargs) -> ScannerEntry:
    """
    Convenience function to create scanner-enabled entry widget.
    
    Args:
        parent: Parent widget
        auto_clear: Whether to automatically clear the entry after each scan
        **kwargs: Additional arguments passed to Entry widget
    
    Returns:
        ScannerEntry widget configured for barcode scanning
    """
    return scanner_manager.create_scanner_entry(parent, auto_clear, **kwargs)


def set_global_scan_callback(callback: Callable[[str], None]):
    """
    Set global scan callback function.
    This will be called whenever a barcode is scanned, regardless of which entry has focus.
    """
    global_scanner.set_scan_callback(callback)
