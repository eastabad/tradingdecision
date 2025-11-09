#!/usr/bin/env node
/**
 * TradingView Screener 爬虫 - Puppeteer版本
 * 与原始TypeScript实现保持一致
 */

const puppeteer = require('puppeteer');
const fs = require('fs').promises;
const path = require('path');

// 从命令行参数或环境变量获取配置
const screenerUrl = process.argv[2] || 'https://www.tradingview.com/screener/';
const source = process.argv[3] || 'main';

async function scrapeTradingView() {
  console.error(`[INFO] Starting TradingView scraper...`);
  console.error(`[INFO] URL: ${screenerUrl}`);
  console.error(`[INFO] Source: ${source}`);

  try {
    // 加载cookies
    const cookiesStr = process.env.TRADINGVIEW_COOKIES;
    if (!cookiesStr) {
      throw new Error('TRADINGVIEW_COOKIES environment variable not found');
    }

    let cookies;
    try {
      const parsed = JSON.parse(cookiesStr);
      
      if (parsed.cookies && Array.isArray(parsed.cookies)) {
        cookies = parsed.cookies;
      } else if (Array.isArray(parsed)) {
        cookies = parsed;
      } else if (parsed.name && parsed.value) {
        cookies = [parsed];
      } else {
        throw new Error('Invalid cookie format');
      }
      
      const validCookies = cookies
        .filter(cookie => cookie.name && cookie.value)
        .map(cookie => {
          const domainCleaned = (cookie.domain || '.tradingview.com').startsWith('.') 
            ? cookie.domain 
            : '.' + cookie.domain;
          
          const puppeteerCookie = {
            name: cookie.name,
            value: cookie.value,
            domain: domainCleaned,
            path: cookie.path || '/',
          };
          
          if (cookie.expires) puppeteerCookie.expires = cookie.expires;
          if (cookie.httpOnly !== undefined) puppeteerCookie.httpOnly = cookie.httpOnly;
          if (cookie.secure !== undefined) puppeteerCookie.secure = cookie.secure;
          if (cookie.sameSite) {
            const sameSite = cookie.sameSite.toLowerCase();
            if (['lax', 'strict', 'none'].includes(sameSite)) {
              puppeteerCookie.sameSite = sameSite.charAt(0).toUpperCase() + sameSite.slice(1);
            }
          }
          
          return puppeteerCookie;
        });
      
      if (validCookies.length === 0) {
        throw new Error('No valid cookies found');
      }
      
      cookies = validCookies;
      console.error(`[INFO] Loaded ${cookies.length} cookies`);
    } catch (err) {
      throw new Error(`Failed to parse cookies: ${err.message}`);
    }

    // 启动浏览器
    console.error('[INFO] Launching Puppeteer browser...');
    
    // 查找Chromium路径（优先使用环境变量，然后PATH中的chromium，最后是硬编码路径）
    const { execSync } = require('child_process');
    let chromiumPath = process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH;
    
    if (!chromiumPath) {
      try {
        chromiumPath = execSync('which chromium').toString().trim();
        console.error(`[INFO] Found Chromium in PATH: ${chromiumPath}`);
      } catch (e) {
        // Fallback to hardcoded path
        chromiumPath = '/nix/store/khk7xpgsm5insk81azy9d560yq4npf77-chromium-131.0.6778.204/bin/chromium';
        console.error('[INFO] Using fallback Chromium path');
      }
    }
    
    console.error(`[INFO] Using Chromium path: ${chromiumPath}`);
    
    const browser = await puppeteer.launch({
      headless: true,
      args: ['--no-sandbox', '--disable-setuid-sandbox', '--disable-blink-features=AutomationControlled'],
      executablePath: chromiumPath,
      protocolTimeout: 180000,
    });

    const page = await browser.newPage();
    
    page.setDefaultTimeout(90000);
    page.setDefaultNavigationTimeout(90000);
    
    await page.setUserAgent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36');
    
    console.error('[INFO] Setting cookies...');
    await page.setCookie(...cookies);
    console.error('[INFO] Cookies set successfully');

    console.error('[INFO] Navigating to TradingView screener...');
    await page.goto(screenerUrl, { waitUntil: 'networkidle2', timeout: 90000 });
    
    console.error('[INFO] Waiting for screener to load...');
    await new Promise(resolve => setTimeout(resolve, 15000));
    
    const pageTitle = await page.title();
    console.error(`[INFO] Page loaded: ${pageTitle}`);
    
    let csvData = '';
    
    // 尝试导出CSV
    try {
      console.error('[INFO] Looking for export button...');
      
      const exportButtonSelectors = [
        'button:has-text("export screener results")',
        'button:has-text("Export screener results")',
        'button:has-text("Export")',
      ];
      
      let exportButton = null;
      for (const selector of exportButtonSelectors) {
        try {
          exportButton = await page.$(selector);
          if (exportButton) {
            console.error(`[INFO] Export button found: ${selector}`);
            break;
          }
        } catch (err) {
          // Continue
        }
      }
      
      if (exportButton) {
        console.error('[INFO] Clicking export button...');
        
        const client = await page.target().createCDPSession();
        await client.send('Page.setDownloadBehavior', {
          behavior: 'allow',
          downloadPath: '/tmp',
        });
        
        await exportButton.click();
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        // Look for CSV option
        const csvSelectors = [
          'button:has-text("CSV")',
          '[role="menuitem"]:has-text("CSV")',
          'div:has-text("CSV")',
        ];
        
        let csvMenuItem = null;
        for (const selector of csvSelectors) {
          try {
            csvMenuItem = await page.$(selector);
            if (csvMenuItem) {
              console.error(`[INFO] CSV option found: ${selector}`);
              break;
            }
          } catch (err) {
            // Continue
          }
        }
        
        if (csvMenuItem) {
          console.error('[INFO] Clicking CSV option...');
          await csvMenuItem.click();
          
          // Wait for download
          await new Promise(resolve => setTimeout(resolve, 5000));
          
          // Find downloaded file
          const files = await fs.readdir('/tmp');
          const csvFile = files.find(f => f.endsWith('.csv') && f.includes('screener'));
          
          if (csvFile) {
            csvData = await fs.readFile(`/tmp/${csvFile}`, 'utf-8');
            console.error(`[INFO] CSV downloaded successfully: ${csvFile}`);
          } else {
            console.error('[WARN] CSV file not found in /tmp');
          }
        }
      }
    } catch (downloadErr) {
      console.error(`[WARN] Download failed: ${downloadErr.message}`);
    }

    // 如果下载失败，抓取表格数据
    if (!csvData) {
      console.error('[INFO] Attempting to scrape table data directly...');
      
      const tableData = await page.evaluate(() => {
        const rows = [];
        
        const table = document.querySelector('table');
        
        if (table) {
          const headers = [];
          const headerCells = table.querySelectorAll('thead th, thead td');
          headerCells.forEach((cell) => {
            headers.push(cell.textContent?.trim() || '');
          });
          
          if (headers.length > 0) {
            rows.push(headers);
          }
          
          const bodyRows = table.querySelectorAll('tbody tr');
          bodyRows.forEach((row) => {
            const cells = row.querySelectorAll('td, th');
            const rowData = [];
            cells.forEach((cell) => {
              rowData.push(cell.textContent?.trim() || '');
            });
            if (rowData.length > 0) {
              rows.push(rowData);
            }
          });
        } else {
          const allTables = document.querySelectorAll('[class*="table"], [role="table"], [class*="grid"]');
          if (allTables.length > 0) {
            const targetTable = allTables[allTables.length - 1];
            
            const headerRow = targetTable.querySelector('[class*="header"], [role="row"]:first-child, tr:first-child');
            if (headerRow) {
              const headers = [];
              const headerCells = headerRow.querySelectorAll('[class*="cell"], [role="columnheader"], [role="cell"], th, td');
              headerCells.forEach((cell) => {
                headers.push(cell.textContent?.trim() || '');
              });
              if (headers.length > 0) {
                rows.push(headers);
              }
            }
            
            const dataRows = targetTable.querySelectorAll('[role="row"]:not(:first-child), tr:not(:first-child)');
            dataRows.forEach((row) => {
              const cells = row.querySelectorAll('[class*="cell"], [role="cell"], td');
              const rowData = [];
              cells.forEach((cell) => {
                rowData.push(cell.textContent?.trim() || '');
              });
              if (rowData.length > 0) {
                rows.push(rowData);
              }
            });
          }
        }
        
        return rows;
      });

      if (tableData.length > 0) {
        csvData = tableData.map(row => 
          row.map(cell => {
            const escaped = cell.replace(/"/g, '""');
            return cell.includes(',') || cell.includes('"') || cell.includes('\n') 
              ? `"${escaped}"` 
              : cell;
          }).join(',')
        ).join('\n');
        console.error(`[INFO] Table data scraped successfully: ${tableData.length} rows`);
      } else {
        console.error('[ERROR] No table data found');
      }
    }

    await browser.close();
    console.error('[INFO] Browser closed');

    if (csvData) {
      // 输出CSV数据到stdout
      console.log(csvData);
      process.exit(0);
    } else {
      console.error('[ERROR] Failed to extract data');
      process.exit(1);
    }
  } catch (error) {
    console.error(`[ERROR] ${error.message}`);
    process.exit(1);
  }
}

scrapeTradingView();
