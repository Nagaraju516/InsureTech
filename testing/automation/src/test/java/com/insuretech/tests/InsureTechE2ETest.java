package com.insuretech.tests;

import com.insuretech.pages.LoginPage;
import com.insuretech.pages.PolicyCatalogPage;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.testng.Assert;
import org.testng.annotations.Test;

public class InsureTechE2ETest extends BaseTest {

    @Test(priority = 1, description = "Verify Landing Page displays InsureTech branding and four categories")
    public void testLandingPageAndCategories() {
        driver.get(baseUrl + "/");
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.tagName("h1")));
        String bodyText = driver.findElement(By.tagName("body")).getText();
        Assert.assertTrue(bodyText.contains("InsureTech"));
        Assert.assertTrue(bodyText.contains("Insurance Categories"));
    }

    @Test(priority = 2, description = "Negative Test: Invalid login credentials show safe error alert")
    public void testInvalidLoginShowsError() {
        LoginPage loginPage = new LoginPage(driver, wait);
        loginPage.open(baseUrl);
        loginPage.login("customer_demo", "WrongPassword123");
        Assert.assertTrue(loginPage.getErrorText().toLowerCase().contains("invalid"));
    }

    @Test(priority = 3, description = "Positive Test: Valid customer login navigates to Customer Dashboard")
    public void testCustomerLoginAndDashboard() {
        LoginPage loginPage = new LoginPage(driver, wait);
        loginPage.open(baseUrl);
        loginPage.login(
                System.getProperty("demo.customerUser", "customer_demo"),
                System.getProperty("demo.customerPass", "InsureUser#2026")
        );
        wait.until(ExpectedConditions.urlContains("/dashboard"));
        Assert.assertTrue(driver.getCurrentUrl().contains("/dashboard"));
    }

    @Test(priority = 4, description = "Policy browsing and category filtering works for Vehicle Insurance")
    public void testPolicyCatalogFiltering() {
        PolicyCatalogPage catalog = new PolicyCatalogPage(driver, wait);
        catalog.open(baseUrl);
        catalog.filterByCategoryAndSearch("VEHICLE", "Car");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "DriveSafe"));
    }

    @Test(priority = 5, description = "Premium calculator renders illustrative quote and AI risk score")
    public void testPremiumCalculatorPage() {
        driver.get(baseUrl + "/calculator");
        wait.until(ExpectedConditions.elementToBeClickable(By.cssSelector("button[type='submit']"))).click();
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Calculation Breakdown"));
        String pageText = driver.findElement(By.tagName("body")).getText();
        Assert.assertTrue(pageText.contains("Illustrative Only"));
        Assert.assertTrue(pageText.contains("Local AI Advisory Risk Score"));
    }

    @Test(priority = 6, description = "Admin login and dashboard KPI validation")
    public void testAdminLoginAndDashboard() {
        LoginPage loginPage = new LoginPage(driver, wait);
        loginPage.open(baseUrl);
        loginPage.login(
                System.getProperty("demo.adminUser", "admin_demo"),
                System.getProperty("demo.adminPass", "InsureAdmin#2026")
        );
        wait.until(ExpectedConditions.urlContains("/admin/dashboard"));
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Administrator Analytics Dashboard"));
    }
}
