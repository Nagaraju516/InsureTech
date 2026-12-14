package com.insuretech.tests;

import com.insuretech.pages.LoginPage;
import com.insuretech.pages.RegisterPage;
import java.time.Duration;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.Test;

public class PublicAndAuthTests extends BaseTest {

    @Test(priority = 1, description = "Verify landing page renders 4 insurance categories")
    public void testLandingPageCategories() {
        driver.get(baseUrl + "/");
        String body = driver.findElement(By.tagName("body")).getText();
        Assert.assertTrue(body.contains("Health Insurance"));
        Assert.assertTrue(body.contains("Life Insurance"));
        Assert.assertTrue(body.contains("Vehicle Insurance"));
        Assert.assertTrue(body.contains("Property Insurance"));
    }

    @Test(priority = 2, description = "Negative test: Login with invalid credentials shows error")
    public void testInvalidLoginShowsError() {
        LoginPage loginPage = new LoginPage(driver);
        loginPage.open(baseUrl);
        loginPage.login("customer_demo", "WrongPassword123!");
        Assert.assertTrue(loginPage.getErrorMessage().toLowerCase().contains("invalid"));
    }

    @Test(priority = 3, description = "Negative test: Registration rejects mismatched passwords")
    public void testRegistrationPasswordMismatch() {
        RegisterPage registerPage = new RegisterPage(driver);
        registerPage.open(baseUrl);
        registerPage.registerCustomer(
                "Test", "User", "sel_mismatch_" + System.currentTimeMillis(),
                "sel_mismatch@example.local", "ValidPass!123", "DifferentPass!123");
        Assert.assertTrue(registerPage.getErrorMessage().contains("do not match"));
    }

    @Test(priority = 4, description = "Positive test: Customer registration redirects to customer dashboard")
    public void testCustomerRegistrationSuccess() {
        RegisterPage registerPage = new RegisterPage(driver);
        registerPage.open(baseUrl);
        long ts = System.currentTimeMillis();
        registerPage.registerCustomer(
                "Selenium", "Tester", "sel_user_" + ts,
                "sel_" + ts + "@example.local", "ValidPass!2026", "ValidPass!2026");

        new WebDriverWait(driver, Duration.ofSeconds(10))
                .until(ExpectedConditions.urlContains("/dashboard"));
        Assert.assertTrue(driver.getCurrentUrl().contains("/dashboard"));
    }

    @Test(priority = 5, description = "Premium calculator computes illustrative breakdown")
    public void testPremiumCalculator() {
        driver.get(baseUrl + "/calculator");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.elementToBeClickable(By.cssSelector("button[type='submit']"))).click();
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Final Illustrative Premium"));
        Assert.assertTrue(driver.findElement(By.tagName("body")).getText().contains("Illustrative demonstration"));
    }
}
