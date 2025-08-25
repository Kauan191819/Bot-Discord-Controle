/**
 * Bot.controle - Google Apps Script
 * Handles expense data from Discord bot and writes to Google Sheets
 */

// Configuration constants
const SHEET_NAME = 'Controle Financeiro';
const DESCRIPTION_COLUMN = 'B';
const VALUE_COLUMN = 'C';
const INSTALLMENT_COLUMN = 'D';
const INSTALLMENT_COUNT_COLUMN = 'E';
const PURCHASE_MONTH_COLUMN = 'F';
const COMPETENCE_MONTH_COLUMN = 'G';

/**
 * Main function to handle POST requests from Discord bot
 */
function doPost(e) {
  try {
    // Parse request data
    const requestData = JSON.parse(e.postData.contents);
    const action = requestData.action;
    
    console.log(`Received action: ${action}`);
    
    // Handle different actions
    switch (action) {
      case 'addExpense':
        return handleAddExpense(requestData.data);
      case 'ping':
        return handlePing();
      default:
        return createErrorResponse(`Ação não reconhecida: ${action}`);
    }
    
  } catch (error) {
    console.error('Error in doPost:', error);
    return createErrorResponse(`Erro no servidor: ${error.toString()}`);
  }
}

/**
 * Handle adding a new expense to the spreadsheet
 */
function handleAddExpense(expenseData) {
  try {
    // Validate required data
    if (!expenseData) {
      return createErrorResponse('Dados da despesa não fornecidos');
    }
    
    const requiredFields = ['descricao', 'valor', 'parcelado', 'parcelas', 'mes_compra'];
    for (const field of requiredFields) {
      if (expenseData[field] === undefined || expenseData[field] === null) {
        return createErrorResponse(`Campo obrigatório ausente: ${field}`);
      }
    }
    
    // Get the spreadsheet
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = spreadsheet.getSheetByName(SHEET_NAME);
    
    if (!sheet) {
      return createErrorResponse(`Aba "${SHEET_NAME}" não encontrada na planilha`);
    }
    
    // Find the appropriate row to insert the expense
    const targetRow = findTargetRow(sheet, expenseData.mes_compra);
    
    if (!targetRow) {
      return createErrorResponse(`Não foi possível encontrar uma linha adequada para o mês ${expenseData.mes_compra}`);
    }
    
    // Write expense data to the sheet
    writeExpenseData(sheet, targetRow, expenseData);
    
    // Log the operation
    console.log(`Expense added successfully: ${expenseData.descricao} - R$ ${expenseData.valor} at row ${targetRow}`);
    
    return createSuccessResponse(`Despesa "${expenseData.descricao}" registrada com sucesso na linha ${targetRow}!`);
    
  } catch (error) {
    console.error('Error in handleAddExpense:', error);
    return createErrorResponse(`Erro ao registrar despesa: ${error.toString()}`);
  }
}

/**
 * Find the appropriate row to insert the expense
 * Looks for a row with matching month in column G and empty description in column B
 */
function findTargetRow(sheet, targetMonth) {
  try {
    const lastRow = sheet.getLastRow();
    
    if (lastRow < 2) {
      throw new Error('Planilha não contém dados suficientes (mínimo 2 linhas)');
    }
    
    // Get all data from competence month column (G) and description column (B)
    const competenceMonthRange = sheet.getRange(`${COMPETENCE_MONTH_COLUMN}2:${COMPETENCE_MONTH_COLUMN}${lastRow}`);
    const competenceMonthValues = competenceMonthRange.getValues().flat();
    
    const descriptionRange = sheet.getRange(`${DESCRIPTION_COLUMN}2:${DESCRIPTION_COLUMN}${lastRow}`);
    const descriptionValues = descriptionRange.getValues().flat();
    
    // Search for matching month with empty description
    for (let i = 0; i < competenceMonthValues.length; i++) {
      const competenceMonth = competenceMonthValues[i];
      const description = descriptionValues[i];
      
      // Convert competence month to string for comparison
      let competenceMonthStr = '';
      if (competenceMonth instanceof Date) {
        // If it's a date, format it as YYYY-MM
        competenceMonthStr = Utilities.formatDate(competenceMonth, 'GMT-3', 'yyyy-MM');
      } else if (typeof competenceMonth === 'string') {
        competenceMonthStr = competenceMonth.trim();
      } else {
        continue; // Skip if not a valid format
      }
      
      // Check if month matches and description is empty
      if (competenceMonthStr === targetMonth && (!description || description.toString().trim() === '')) {
        return i + 2; // +2 because arrays are 0-indexed and we start from row 2
      }
    }
    
    // If no exact match found, look for any empty row with the same month
    console.log(`No exact match found for month ${targetMonth}, checking for alternative rows...`);
    
    // Alternative: find any row with empty description (regardless of month) - NOT RECOMMENDED
    // This is a fallback and should be logged as a warning
    for (let i = 0; i < descriptionValues.length; i++) {
      const description = descriptionValues[i];
      if (!description || description.toString().trim() === '') {
        console.warn(`Using alternative row ${i + 2} (month mismatch warning)`);
        return i + 2;
      }
    }
    
    return null; // No suitable row found
    
  } catch (error) {
    console.error('Error in findTargetRow:', error);
    throw error;
  }
}

/**
 * Write expense data to the specified row
 */
function writeExpenseData(sheet, row, expenseData) {
  try {
    // Prepare data for writing
    const descricao = expenseData.descricao;
    const valor = parseFloat(expenseData.valor); // Convert to number for proper formatting
    const parceladoText = expenseData.parcelado ? 'Sim' : 'Não';
    const parcelas = parseInt(expenseData.parcelas);
    const mesCompra = expenseData.mes_compra;
    
    // Write data to respective columns
    sheet.getRange(`${DESCRIPTION_COLUMN}${row}`).setValue(descricao);
    sheet.getRange(`${VALUE_COLUMN}${row}`).setValue(valor);
    sheet.getRange(`${INSTALLMENT_COLUMN}${row}`).setValue(parceladoText);
    sheet.getRange(`${INSTALLMENT_COUNT_COLUMN}${row}`).setValue(parcelas);
    sheet.getRange(`${PURCHASE_MONTH_COLUMN}${row}`).setValue(mesCompra);
    
    // Format the value column as currency
    sheet.getRange(`${VALUE_COLUMN}${row}`).setNumberFormat('R$ #,##0.00');
    
    console.log(`Data written to row ${row}: ${descricao}, ${valor}, ${parceladoText}, ${parcelas}, ${mesCompra}`);
    
  } catch (error) {
    console.error('Error in writeExpenseData:', error);
    throw error;
  }
}

/**
 * Handle ping requests to check connectivity
 */
function handlePing() {
  try {
    // Check if the spreadsheet and sheet exist
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = spreadsheet.getSheetByName(SHEET_NAME);
    
    if (!sheet) {
      return createErrorResponse(`Aba "${SHEET_NAME}" não encontrada`);
    }
    
    return createSuccessResponse('Google Apps Script funcionando corretamente');
    
  } catch (error) {
    console.error('Error in handlePing:', error);
    return createErrorResponse(`Erro no ping: ${error.toString()}`);
  }
}

/**
 * Create a success response
 */
function createSuccessResponse(message) {
  const response = {
    success: true,
    message: message,
    timestamp: new Date().toISOString()
  };
  
  return ContentService
    .createTextOutput(JSON.stringify(response))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Create an error response
 */
function createErrorResponse(error) {
  const response = {
    success: false,
    error: error,
    timestamp: new Date().toISOString()
  };
  
  return ContentService
    .createTextOutput(JSON.stringify(response))
    .setMimeType(ContentService.MimeType.JSON);
}

/**
 * Test function to debug the script locally
 * This function can be run from the Apps Script editor for testing
 */
function testAddExpense() {
  const testData = {
    descricao: 'Teste Bot',
    valor: '100.50',
    parcelado: true,
    parcelas: 5,
    mes_compra: '2025-08'
  };
  
  const result = handleAddExpense(testData);
  console.log('Test result:', result.getContent());
}

/**
 * Investigation function for existing automation conflicts
 * This function analyzes column M for existing formulas or automations
 */
function investigateColumnMAutomation() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = spreadsheet.getSheetByName(SHEET_NAME);
    
    if (!sheet) {
      console.error(`Sheet "${SHEET_NAME}" not found`);
      return;
    }
    
    const lastRow = sheet.getLastRow();
    console.log(`Investigating column M automation in ${lastRow} rows...`);
    
    // Get all values and formulas from column M
    const columnMRange = sheet.getRange(`M1:M${lastRow}`);
    const values = columnMRange.getValues();
    const formulas = columnMRange.getFormulas();
    
    let hasFormulas = false;
    let hasValues = false;
    let formulaCount = 0;
    let valueCount = 0;
    
    for (let i = 0; i < values.length; i++) {
      const value = values[i][0];
      const formula = formulas[i][0];
      
      if (formula && formula.trim() !== '') {
        hasFormulas = true;
        formulaCount++;
        console.log(`Row ${i + 1}: Formula found - ${formula}`);
      } else if (value && value.toString().trim() !== '') {
        hasValues = true;
        valueCount++;
        console.log(`Row ${i + 1}: Value found - ${value}`);
      }
    }
    
    // Summary report
    console.log('\n=== COLUMN M AUTOMATION INVESTIGATION REPORT ===');
    console.log(`Total rows analyzed: ${lastRow}`);
    console.log(`Rows with formulas: ${formulaCount}`);
    console.log(`Rows with values: ${valueCount}`);
    console.log(`Has formulas: ${hasFormulas}`);
    console.log(`Has values: ${hasValues}`);
    
    if (hasFormulas) {
      console.log('\n⚠️ WARNING: Column M contains formulas that may conflict with bot operations');
      console.log('Recommendation: Review and potentially disable these automations');
    } else if (hasValues) {
      console.log('\n📝 INFO: Column M contains values but no formulas');
      console.log('Recommendation: Monitor for any external automation tools');
    } else {
      console.log('\n✅ OK: Column M appears to be empty - no conflicts detected');
    }
    
    return {
      hasFormulas,
      hasValues,
      formulaCount,
      valueCount,
      totalRows: lastRow
    };
    
  } catch (error) {
    console.error('Error investigating column M:', error);
    return null;
  }
}

/**
 * Function to temporarily disable column M automation
 * USE WITH CAUTION - This will replace all formulas with their current values
 */
function disableColumnMAutomation() {
  try {
    const spreadsheet = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = spreadsheet.getSheetByName(SHEET_NAME);
    
    if (!sheet) {
      console.error(`Sheet "${SHEET_NAME}" not found`);
      return false;
    }
    
    const lastRow = sheet.getLastRow();
    const columnMRange = sheet.getRange(`M1:M${lastRow}`);
    
    // Get current values (this will convert formulas to values)
    const values = columnMRange.getValues();
    
    // Clear the range and set values only (removing formulas)
    columnMRange.clearContent();
    columnMRange.setValues(values);
    
    console.log(`Column M automation disabled - ${lastRow} rows processed`);
    return true;
    
  } catch (error) {
    console.error('Error disabling column M automation:', error);
    return false;
  }
}
