package com.insuretech.tests;

import com.insuretech.pages.CalculatorPage;
import java.time.Duration;
import org.openqa.selenium.By;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.testng.Assert;
import org.testng.annotations.Test;

public class CalculatorRegressionTests extends BaseTest {

    @Test(groups = {"smoke", "regression"}, description = "Verify sample preset switches category and calculates tier comparison")
    public void testSamplePresetAndTierComparison() {
        CalculatorPage calcPage = new CalculatorPage(driver);
        calcPage.open(baseUrl);
        WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        wait.until(ExpectedConditions.elementToBeClickable(By.xpath("//button[contains(.,'Sample Life Quote')]"))).click();
        calcPage.calculateDefaultQuote();
        wait.until(ExpectedConditions.textToBePresentInElementLocated(By.tagName("body"), "3-Tier Quote Comparison"));
        Assert.assertTrue(calcPage.hasTierComparison());
    }
}
