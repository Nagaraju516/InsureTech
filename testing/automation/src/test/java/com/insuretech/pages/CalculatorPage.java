package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class CalculatorPage extends BasePage {
    public CalculatorPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/calculator");
    }

    public void calculateDefaultQuote() {
        click(By.cssSelector("button[type='submit']"));
    }

    public boolean hasTierComparison() {
        return getBodyText().contains("3-Tier Quote Comparison");
    }
}
