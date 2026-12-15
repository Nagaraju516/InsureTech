package com.insuretech.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;

public class AdminDashboardPage extends BasePage {
    private static final By KPI_CARDS = By.cssSelector(".kpi-card");

    public AdminDashboardPage(WebDriver driver) {
        super(driver);
    }

    public void open(String baseUrl) {
        driver.get(baseUrl + "/admin/dashboard");
    }

    public int getKpiCardCount() {
        waitVisible(KPI_CARDS);
        return driver.findElements(KPI_CARDS).size();
    }

    public boolean hasAnalyticsHeading() {
        return getBodyText().contains("Administrator Analytics Dashboard");
    }
}
