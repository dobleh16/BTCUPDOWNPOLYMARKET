# BTC 5m Polymarket Bot (v2)

[English](#english) | [Espanol](#espanol)

---

## English

Automated trading bot for the "BTC Up or Down" 5-minute markets on Polymarket.

This bot implements an advanced volatility model based on Binance Spot data (using Exponentially Weighted Moving Average - EWMA) to estimate the fair probability of the price closing up or down. It calculates market edges by comparing this probability against Polymarket's order book prices, adjusting for "fat tails" using a Student's t-distribution.

### Technical Overview
- **Pricing Model**: Calculates the Fair Probability using EWMA volatility and a Student's t-distribution to model crypto market fat tails accurately.
- **Risk Management**: Dynamic regime detection using historical median volatility. Strict fixed-USD staking and automatic kill-switches to halt trading during abnormal volatility.
- **Execution**: FOK (Fill-Or-Kill) order logic directly on the Polymarket CLOB.

### Environment Setup
1. Clone the repository and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copy the `.env.example` file to `.env` and configure your variables.

### Telegram Bot Setup
To receive notifications, you need to create a Telegram bot:
1. Open Telegram and search for **@BotFather**.
2. Send the `/newbot` command and follow the instructions to set a name and username.
3. Copy the **HTTP API Token** provided and paste it into `.env` under `TELEGRAM_BOT_TOKEN`.
4. Use a bot like `@userinfobot` to get your **Chat ID** and place it in `TELEGRAM_CHAT_ID`.
5. Send an initial message to your new bot to allow it to message you.

### Polymarket Wallet Setup
> **SECURITY WARNING**: DO NOT connect your fully funded main wallet initially.
> The bot defaults to a `--dry-run` mode. Use test credentials or a new wallet with zero or minimal funds during the testing phase.
> Only after verifying the risk manager and execution behavior should you fund the wallet with the exact amount you are willing to risk.

### Execution

**Backtest (Required before trading)**:
```bash
python -m src.backtest
```

**Dry-Run Mode (Recommended for initial tests)**:
```bash
python -m src.main --dry-run
```

**Live Mode (Only after validating dry-run)**:
```bash
python -m src.main --execute
```

---

## Espanol

Bot de trading automatizado para los mercados de "BTC Up or Down" de 5 minutos en Polymarket.

Este bot implementa un modelo de volatilidad avanzado basado en datos de Binance Spot (utilizando Promedios Moviles Ponderados Exponencialmente - EWMA) para estimar la probabilidad justa de que el precio cierre al alza o a la baja. Calcula las ventajas del mercado (edges) comparando esta probabilidad con los precios del libro de ordenes de Polymarket, ajustando las "colas pesadas" utilizando una distribucion t de Student.

### Resumen Tecnico
- **Modelo de Precios**: Calcula la Probabilidad Justa utilizando la volatilidad EWMA y una distribucion t de Student para modelar con precision las colas pesadas del mercado cripto.
- **Gestion de Riesgos**: Deteccion dinamica de regimenes mediante volatilidad mediana historica. Uso estricto de apuestas fijas en USD y frenos de emergencia (kill-switches) para detener el trading durante volatilidad anormal.
- **Ejecucion**: Logica de ordenes FOK (Fill-Or-Kill) directamente en el CLOB de Polymarket.

### Setup de Entorno
1. Clona el repositorio e instala dependencias:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Copia el archivo `.env.example` a `.env` y configura tus variables.

### Telegram Bot Setup
Para recibir notificaciones, necesitas crear un bot de Telegram:
1. Abre Telegram y busca a **@BotFather**.
2. Enviale el comando `/newbot` y sigue las instrucciones para darle un nombre y username.
3. Copia el **HTTP API Token** que te proporciona y pegalo en `.env` bajo `TELEGRAM_BOT_TOKEN`.
4. Busca un bot como `@userinfobot` para obtener tu **Chat ID** y ponlo en `TELEGRAM_CHAT_ID`.
5. Envia un mensaje inicial a tu nuevo bot para que pueda comenzar a enviarte mensajes.

### Polymarket Wallet Setup
> **ADVERTENCIA DE SEGURIDAD**: NO conectes tu wallet principal fondeada al principio.
> El bot tiene un modo `--dry-run` por defecto. Utiliza credenciales de prueba o una wallet nueva con cero o pocos fondos durante el periodo de pruebas.
> Solamente cuando hayas verificado el comportamiento del gestor de riesgos y ejecucion, fondea la wallet con la cantidad exacta que estas dispuesto a arriesgar.

### Ejecucion

**Backtest (Requerido antes de operar)**:
```bash
python -m src.backtest
```

**Modo Dry-Run (Recomendado para pruebas iniciales)**:
```bash
python -m src.main --dry-run
```

**Modo Live (Solo despues de validar el dry-run)**:
```bash
python -m src.main --execute
```
