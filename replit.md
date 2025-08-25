# Overview

Bot.controle is a Discord bot designed to automatically track and register expenses to Google Sheets using slash commands. The bot provides a seamless interface for users to input expense data through Discord, which is then validated, formatted, and sent to a Google Sheets spreadsheet via Google Apps Script integration. The system focuses on intelligent data allocation based on purchase month matching and comprehensive data validation.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Application Structure
The bot follows a modular architecture with clear separation of concerns:

- **Main Entry Point**: `main.py` handles environment configuration, logging setup, and bot initialization
- **Bot Core**: `bot.py` contains the main ExpenseBot class extending Discord's commands.Bot
- **Utility Modules**: Separate modules for data validation (`utils/validation.py`) and formatting (`utils/data_formatter.py`)

## Discord Integration
The bot uses Discord.py with slash commands for modern Discord interaction patterns. It implements:
- Slash command registration and synchronization
- Intent-based permissions for message content access
- Activity status management for user feedback
- Comprehensive error handling with Portuguese language responses

## Data Processing Pipeline
The expense registration follows a three-stage pipeline:
1. **Validation**: Input sanitization and business rule enforcement through DataValidator
2. **Formatting**: Data transformation for Google Sheets compatibility via DataFormatter
3. **Transmission**: HTTP POST requests to Google Apps Script endpoint

## Google Sheets Integration
The bot communicates with Google Sheets through Google Apps Script as an intermediary:
- Expense data is sent via HTTP POST to a deployed Apps Script web app
- The script handles intelligent row allocation based on month matching in column G
- Data is populated across columns B-F (Description, Total Value, Installment Status, Number of Installments, Purchase Month)

## Error Handling and Logging
Comprehensive logging system with dual output (file and console) for debugging and monitoring. Portuguese language error messages provide clear user feedback for validation failures and integration issues.

# External Dependencies

## Discord API
- **discord.py**: Primary library for Discord bot functionality
- **Slash Commands**: Modern Discord interaction system for user input
- **Bot Intents**: Message content access for command processing

## Google Services
- **Google Apps Script**: Server-side JavaScript execution environment for spreadsheet manipulation
- **Google Sheets API**: Indirect access through Apps Script for data persistence
- **Google Apps Script Web App**: RESTful endpoint for expense data submission

## Python Libraries
- **aiohttp**: Asynchronous HTTP client for Google Apps Script communication
- **python-dotenv**: Environment variable management for secure configuration
- **logging**: Built-in Python logging for application monitoring

## Configuration Management
- **Environment Variables**: Secure storage of Discord bot token and Google Apps Script URL
- **dotenv**: Local development environment configuration

## Data Format Dependencies
- **JSON**: Data serialization format for API communication
- **Portuguese Language**: Localized error messages and user interface
- **Date Format**: YYYY-MM format for month specification and matching