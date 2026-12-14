package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.Select;
import org.openqa.selenium.support.ui.WebDriverWait;

public class PolicyCatalogPage {
    private final WebDriver driver;
    private final WebDriverWait wait;

    private final By searchInput = By.id("policy-search");
    private final By categorySelect = By.id("policy-category");
    private final By filterBtn = By.cssSelector("form button[type='submit']");

    public PolicyCatalogPage(WebDriver driver, WebDriverWait wait) {
        this.driver = driver;
        this.wait = wait;
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/policies");
        wait.until(ExpectedConditions.visibilityOfElementLocated(categorySelect));
    }

    public void filterByCategoryAndSearch(String categoryCode, String keyword) {
        new Select(driver.findElement(categorySelect)).selectByValue(categoryCode);
        driver.findElement(searchInput).clear();
        driver.findElement(searchInput).sendKeys(keyword);
        driver.findElement(filterBtn).click();
    }
}
