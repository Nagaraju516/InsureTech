package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class AdminClaimsPage extends BasePage {
    private static final By EXPORT_CSV_BTN = By.xpath("//button[contains(.,'Export Claims CSV')]");
    private static final By STATUS_FILTER = By.cssSelector("select.form-control");

    public AdminClaimsPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/admin/claims");
    }

    public boolean hasExportCsvButton() {
        return !driver.findElements(EXPORT_CSV_BTN).isEmpty();
    }

    public boolean hasStatusFilter() {
        return !driver.findElements(STATUS_FILTER).isEmpty();
    }
}
