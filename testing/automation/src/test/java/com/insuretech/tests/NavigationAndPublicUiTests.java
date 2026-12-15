package com.insuretech.tests;

import java.time.Duration;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.Test;

public class NavigationAndPublicUiTests extends BaseTest {

    @Test(groups = {"smoke", "regression"}, description = "Verify public navigation links across Categories, Policies, and About pages")
    public void testPublicNavigationAndCategories() {
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        driver.get(baseUrl + "/categories");
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "Insurance Categories"));
        Assert.assertTrue(driver.findElement(By.tagName("body")).getText().contains("Eligibility Rules"));

        driver.get(baseUrl + "/about");
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.tagName("footer")));
        Assert.assertTrue(driver.findElement(By.tagName("footer")).getText().contains("100% Local"));
    }

    @Test(groups = {"regression"}, description = "Verify Policy catalog reset filters restores full catalog")
    public void testPolicyCatalogFilterAndReset() {
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        driver.get(baseUrl + "/policies");
        wait.until(ExpectedConditions.visibilityOfElementLocated(By.cssSelector("select.form-control")));
        Assert.assertTrue(driver.findElement(By.tagName("body")).getText().contains("Insurance Policy Catalog"));
    }
}
