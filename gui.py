"""Tkinter GUI for Binance Futures testnet trading."""

import tkinter as tk
from tkinter import ttk, messagebox

from bot.client import create_futures_client, MissingCredentialsError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import (
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    OrderValidationError,
)


class TradingApp:

    _SIDES = ("BUY", "SELL")
    _ORDER_TYPES = ("MARKET", "LIMIT")

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Binance Futures Testnet Trading Bot")
        self.root.geometry("440x460")
        self.root.resizable(False, False)

        setup_logger()

        # Defer client creation so the window still renders on bad creds
        self._exchange_client = None

        self._build_form()
        self._build_output()

    # ── UI construction ──────────────────────────────────────────

    def _build_form(self) -> None:
        frame = ttk.Frame(self.root, padding=15)
        frame.pack(fill="x")

        ttk.Label(frame, text="Symbol").grid(row=0, column=0, sticky="w")
        self.symbol_entry = ttk.Entry(frame)
        self.symbol_entry.grid(row=0, column=1, pady=5, sticky="ew")
        self.symbol_entry.insert(0, "BTCUSDT")

        ttk.Label(frame, text="Side").grid(row=1, column=0, sticky="w")
        self.side_combo = ttk.Combobox(
            frame, values=list(self._SIDES), state="readonly"
        )
        self.side_combo.grid(row=1, column=1, pady=5, sticky="ew")
        self.side_combo.current(0)

        ttk.Label(frame, text="Order Type").grid(row=2, column=0, sticky="w")
        self.type_combo = ttk.Combobox(
            frame, values=list(self._ORDER_TYPES), state="readonly"
        )
        self.type_combo.grid(row=2, column=1, pady=5, sticky="ew")
        self.type_combo.current(0)
        self.type_combo.bind("<<ComboboxSelected>>", self._toggle_price_field)

        ttk.Label(frame, text="Quantity").grid(row=3, column=0, sticky="w")
        self.quantity_entry = ttk.Entry(frame)
        self.quantity_entry.grid(row=3, column=1, pady=5, sticky="ew")
        self.quantity_entry.insert(0, "0.01")

        ttk.Label(frame, text="Price").grid(row=4, column=0, sticky="w")
        self.price_entry = ttk.Entry(frame)
        self.price_entry.grid(row=4, column=1, pady=5, sticky="ew")

        frame.columnconfigure(1, weight=1)

        btn_frame = ttk.Frame(self.root, padding=(15, 5))
        btn_frame.pack(fill="x")

        ttk.Button(btn_frame, text="Place Order", command=self._submit_order).pack(
            side="left", expand=True, fill="x", padx=(0, 5)
        )
        ttk.Button(btn_frame, text="Clear", command=self._clear_output).pack(
            side="right", expand=True, fill="x", padx=(5, 0)
        )

    def _build_output(self) -> None:
        wrapper = ttk.Frame(self.root, padding=15)
        wrapper.pack(fill="both", expand=True)

        ttk.Label(wrapper, text="Output").pack(anchor="w")

        self.output_text = tk.Text(wrapper, height=12, wrap="word", state="disabled")
        self.output_text.pack(fill="both", expand=True)

    # ── Helpers ──────────────────────────────────────────────────

    def _toggle_price_field(self, _event: tk.Event = None) -> None:
        if self.type_combo.get() == "MARKET":
            self.price_entry.delete(0, tk.END)
            self.price_entry.config(state="disabled")
        else:
            self.price_entry.config(state="normal")

    def _clear_output(self) -> None:
        self.output_text.config(state="normal")
        self.output_text.delete("1.0", tk.END)
        self.output_text.config(state="disabled")

    def _append_output(self, message: str) -> None:
        self.output_text.config(state="normal")
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.output_text.config(state="disabled")

    def _ensure_client(self):
        """Lazy-init exchange client; raises on missing creds."""
        if self._exchange_client is None:
            self._exchange_client = create_futures_client()
        return self._exchange_client

    # ── Order submission ─────────────────────────────────────────

    def _submit_order(self) -> None:
        symbol = self.symbol_entry.get().strip().upper()
        side = self.side_combo.get()
        order_type = self.type_combo.get()

        try:
            quantity = float(self.quantity_entry.get())
        except ValueError:
            messagebox.showerror("Input Error", "Quantity must be a number")
            return

        price_raw = self.price_entry.get().strip()
        try:
            price = float(price_raw) if price_raw else None
        except ValueError:
            messagebox.showerror("Input Error", "Price must be a number")
            return

        try:
            validate_side(side)
            validate_order_type(order_type)
            validate_quantity(quantity)
            validate_price(price, order_type)
        except OrderValidationError as exc:
            messagebox.showerror("Validation Error", str(exc))
            return

        try:
            client = self._ensure_client()
        except MissingCredentialsError as exc:
            messagebox.showerror("Config Error", str(exc))
            return

        self._append_output(
            f"→ {side} {order_type}  {quantity} {symbol}"
            + (f" @ {price}" if price else "")
        )

        try:
            receipt = place_order(client, symbol, side, order_type, quantity, price)
        except Exception as exc:
            messagebox.showerror("Order Error", str(exc))
            self._append_output(f"✗ {exc}")
            return

        self._append_output(
            f"✓ id={receipt.get('orderId')}  "
            f"status={receipt.get('status')}  "
            f"qty={receipt.get('executedQty')}  "
            f"avg={receipt.get('avgPrice', 'N/A')}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    TradingApp(root)
    root.mainloop()