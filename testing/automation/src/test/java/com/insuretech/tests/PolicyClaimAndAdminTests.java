package com.insuretech.tests;

import com.insuretech.pages.LoginPage;
import java.time.Duration;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.Select;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.Test;

public class PolicyClaimAndAdminTests extends BaseTest {

    @Test(priority = 1, description = "Policy browsing, category filter, and side-by-side comparison")
    public void testPolicyListingAndComparison() {
        driver.get(baseUrl + "/policies");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.numberOfElementsToBeMoreThan(By.xpath("//button[contains(.,'Compare')]"), 1));

        var compareButtons = driver.findElements(By.xpath("//button[contains(.,'Compare')]"));
        compareButtons.get(0).click();
        compareButtons.get(1).click();
        driver.findElement(By.xpath("//button[contains(.,'Compare Selected')]")).click();

        wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector(".modal-panel")));
        Assert.assertTrue(driver.findElement(By.cssSelector(".modal-panel")).getText().contains("Side-by-Side Policy Comparison"));
    }

    @Test(priority = 2, description = "Customer login, policy list, and claim tracking verification")
    public void testCustomerPortalNavigation() {
        LoginPage loginPage = new LoginPage(driver);
        loginPage.open(baseUrl);
        loginPage.login("customer_demo", "InsureUser#2026");

        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.urlContains("/dashboard"));

        driver.get(baseUrl + "/my-policies");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "My Insurance Policies"));

        driver.get(baseUrl + "/claims");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Claim Tracking"));
    }

    @Test(priority = 3, description = "Admin login, dashboard analytics, fraud alerts, and claim review screen")
    public void testAdminDashboardAndFraudAlerts() {
        LoginPage loginPage = new LoginPage(driver);
        loginPage.open(baseUrl);
        loginPage.login("admin_demo", "InsureAdmin#2026");

        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.urlContains("/admin/dashboard"));
        String dashText = driver.findElement(By.tagName("body")).getText();
        Assert.assertTrue(dashText.contains("Administrator Analytics Dashboard"));
        Assert.assertTrue(dashText.contains("Policies by Insurance Category"));

        driver.get(baseUrl + "/admin/fraud-alerts");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Advisory Fraud Alerts"));

        driver.get(baseUrl + "/admin/claims");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Claim Review Workspace"));
    }

    @Test(priority = 4, description = "Boundary test: Customer cannot access admin dashboard route")
    public void testCustomerBlockedFromAdminRoute() {
        LoginPage loginPage = new LoginPage(driver);
        loginPage.open(baseUrl);
        loginPage.login("customer_demo", "InsureUser#2026");

        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.urlContains("/dashboard"));

        driver.get(baseUrl + "/admin/dashboard");
        wait.until(ExpectedConditions.urlContains("/dashboard"));
        Assert.assertFalse(driver.getCurrentUrl().contains("/admin/dashboard"));
    }
}
