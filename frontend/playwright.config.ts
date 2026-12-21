import { defineConfig } from '@playwright/test'
export default defineConfig({testDir:'tests',timeout:30000,use:{headless:true,viewport:{width:1440,height:900},browserName:'chromium',launchOptions:{executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'}},reporter:'list',workers:1})
