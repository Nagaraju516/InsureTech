package com.insuretech.tests;

import com.insuretech.pages.LoginPage;
import java.time.Duration;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.Test;

public class SecurityBoundaryTests extends BaseTest {

    @Test(groups = {"security", "regression"}, description = "Verify unauthenticated user visiting /my-policies redirects to /login")
    public void testUnauthenticatedRedirectToLogin() {
        driver.get(baseUrl + "/my-policies");
        new WebDriverWait(driver, Duration.ofSeconds(10))
                .until(ExpectedConditions.urlContains("/login"));
        Assert.assertTrue(driver.getCurrentUrl().contains("/login"));
    }

    @Test(groups = {"security"}, description = "Verify authenticated customer is blocked from /admin/audit-logs")
    public void testCustomerBlockedFromAdminAuditLogs() {
        LoginPage loginPage = new LoginPage(driver);
        loginPage.open(baseUrl);
        loginPage.login("customer_demo", "InsureUser#2026");
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.urlContains("/dashboard"));

        driver.get(baseUrl + "/admin/audit-logs");
        wait.until(ExpectedConditions.urlContains("/dashboard"));
        Assert.assertFalse(driver.getCurrentUrl().contains("/admin/audit-logs"));
    }
}
